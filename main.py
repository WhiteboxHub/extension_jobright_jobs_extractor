from playwright.sync_api import sync_playwright
import config
import json
from utils import logger, human_delay
from job_activity_logger import JobActivityLogger

class JobExtractor:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None
        self.activity_logger = JobActivityLogger()
        self.jobs_dict = {}

    def start(self):
        """Starts the browser session."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=config.HEADLESS,
            slow_mo=config.SLOW_MO,
            args=["--start-maximized"]
        )
        self.context = self.browser.new_context(no_viewport=True)
        self.page = self.context.new_page()
        logger.info("Browser started.")

    def login(self):
        """Logs into JobRight.ai."""
        try:
            logger.info("Navigating to JobRight.ai homepage...")
            self.page.goto("https://jobright.ai/")
            human_delay(3, 5)

            # Click Sign In from Homepage if not already on login/dashboard
            if "login" not in self.page.url and "dashboard" not in self.page.url:
                logger.info("Clicking 'SIGN IN' from homepage...")
                sign_in_home = self.page.locator("span.ant-typography:has-text('SIGN IN'), button:has-text('SIGN IN')").first
                if sign_in_home.count() > 0:
                    sign_in_home.click()
                    human_delay(2, 4)
                else:
                    logger.warning("'SIGN IN' button not found on homepage. Trying direct login URL...")
                    self.page.goto("https://jobright.ai/login")
                    human_delay(2, 4)

            # Check if already logged in
            if self.page.locator("a[href*='dashboard']").count() > 0:
                logger.info("Already logged in.")
                return

            # Wait for login form
            logger.info("Waiting for login form...")
            try:
                # Prioritize login fields over signup
                self.page.wait_for_selector("input#basic_email, input[id='basic_email']", timeout=15000)
            except:
                logger.warning("Basic email field not found. Trying generic email input...")
                self.page.wait_for_selector("input[type='email']", timeout=10000)

            logger.info("Entering credentials...")
            
            # 1. Fill Email
            email_field = self.page.locator("#basic_email, input[id='basic_email']").first
            if email_field.count() > 0:
                email_field.fill(config.EMAIL)
            else:
                self.page.locator("input[type='email'], input[placeholder*='Email']").first.fill(config.EMAIL)

            # 2. Fill Password
            password_field = self.page.locator("#basic_password, input[id='basic_password']").first
            if password_field.count() > 0:
                password_field.fill(config.PASSWORD)
            else:
                self.page.locator("input[type='password'], input[placeholder*='Password']").first.fill(config.PASSWORD)

            # 3. Submit Form
            logger.info("Submitting login form via Enter...")
            password_field.press("Enter")
            
            # Wait for dashboard OR onboarding
            try:
                self.page.wait_for_function("() => window.location.href.includes('dashboard') || window.location.href.includes('onboarding') || document.body.innerText.includes('Orion')", timeout=config.TIMEOUT)
                logger.info("Login process completed.")
                human_delay(3, 5)
            except:
                logger.error("Login timed out or redirection failed. Trying Sign In button as fallback...")
                try:
                    self.page.click("button[type='submit']:has-text('SIGN IN')", force=True)
                    human_delay(5, 8)
                except:
                    pass

        except Exception as e:
            logger.error(f"Login failed: {e}")

    def search_jobs(self, keyword):
        """Searches for jobs by navigating directly to the search URL."""
        try:
            keywords = keyword.replace(" ", "%20")
            location = config.LOCATION.replace(" ", "%20")
            search_url = f"https://jobright.ai/jobs?keywords={keywords}&location={location}"
            
            logger.info(f"Navigating directly to search URL: {search_url}")
            self.page.goto(search_url)
            human_delay(5, 8) 
            logger.info("Search results page loaded.")

        except Exception as e:
            logger.error(f"Search navigation failed: {e}")

    def extract_jobs(self):
        """Extracts job list incrementally using scrolling on the internal container."""
        try:
            logger.info("Starting robust incremental job extraction...")
            jobs_dict = {}
            max_scrolls = 60
            scroll_count = 0
            no_new_count = 0
            
            # Get visit ID from URL if present
            visit_id = ""
            try:
                current_url = self.page.url
                if "visit=" in current_url:
                    visit_id = current_url.split("visit=")[1].split("&")[0]
            except:
                pass
            
            # Wait for the scrollable container
            try:
                self.page.wait_for_selector("#scrollableDiv", timeout=15000)
                logger.info("Scrollable container found.")
            except:
                logger.warning("Scrollable container #scrollableDiv not found. Trying best effort...")

            while scroll_count < max_scrolls and no_new_count < 5:
                # Get current visible cards
                # The cards have classes like 'index_job-card__AsPKC'
                cards = self.page.locator("div[class*='index_job-card__']").all()
                new_found_in_this_scroll = 0
                
                for card in cards:
                    try:
                        # 1. Job ID from element ID (very reliable on this site)
                        job_id = card.get_attribute("id")
                        if not job_id or job_id in jobs_dict:
                            continue
                        
                        # 2. Title
                        title_selectors = ["[class*='index_job-title']", "h2.ant-typography", ".job-title"]
                        title = "N/A"
                        for sel in title_selectors:
                            el = card.locator(sel).first
                            if el.count() > 0:
                                text = el.inner_text().strip()
                                if text:
                                    title = text
                                    break
                        
                        # 3. Company
                        company_selectors = ["[class*='index_company-name']", ".company-name", "[class*='index_third-row'] div"]
                        company = ""
                        for sel in company_selectors:
                            el = card.locator(sel).first
                            if el.count() > 0:
                                text = el.inner_text().strip()
                                if text and text != "/":
                                    company = text
                                    break
                        
                        # 4. Location
                        location = "N/A"
                        # Strategy A: Find the img with alt='position' (location icon)
                        meta_items = card.locator("[class*='index_job-metadata-item'], .job-metadata-item").all()
                        for item in meta_items:
                            if item.locator("img[alt='position']").count() > 0:
                                location = item.inner_text().strip()
                                break
                        
                        # Strategy B fallback: If location still N/A, try common text patterns
                        if location == "N/A":
                            for item in meta_items:
                                text = item.inner_text().strip()
                                # Location usually doesn't have digits (salaries do) or '$'
                                if text and '$' not in text and not any(c.isdigit() for c in text):
                                    location = text
                                    break
                        
                        # 5. Link & Job ID refinement
                        # Pure Job ID extraction (usually 24 hex chars)
                        clean_job_id = "N/A"
                        if job_id and len(job_id) >= 24:
                            # If it's a long string with a dash, the ID might be after the dash or the whole thing
                            # But usually it's just the hex string
                            if "-" in job_id:
                                parts = job_id.split("-")
                                if len(parts[-1]) >= 24:
                                    clean_job_id = parts[-1]
                                else:
                                    clean_job_id = job_id
                            else:
                                clean_job_id = job_id

                        link = "N/A"
                        # Strategy: Construct direct info link
                        if clean_job_id != "N/A":
                            link = f"https://jobright.ai/jobs/info/{clean_job_id}"
                            if visit_id:
                                link += f"?visit={visit_id}"
                        
                        # Fallback if id-based construction failed
                        if link == "N/A":
                            anchor = card.locator("a[href*='/jobs/']").first
                            if anchor.count() > 0:
                                href = anchor.get_attribute("href")
                                if href:
                                    if "/info/" in href:
                                        link = f"https://jobright.ai{href}" if href.startswith("/") else href
                                    else:
                                        # Convert /jobs/ID to /jobs/info/ID
                                        job_id_from_href = href.split("/")[-1].split("?")[0]
                                        link = f"https://jobright.ai/jobs/info/{job_id_from_href}"
                                        if visit_id and "visit=" not in link:
                                            link += f"?visit={visit_id}"

                        if title != "N/A" and title != "":
                            # Use a combination for uniqueness if job_id is weak
                            record_id = clean_job_id if (clean_job_id != "N/A") else f"{title}-{company}"
                            
                            jobs_dict[record_id] = {
                                "title": title,
                                "company": company,
                                "location": location,
                                "link": link,
                                "job_id": clean_job_id
                            }
                            new_found_in_this_scroll += 1
                            logger.info(f"Captured [{len(jobs_dict)}]: {title} @ {company} ({location})")

                    except Exception as inner_e:
                        continue

                if new_found_in_this_scroll == 0:
                    no_new_count += 1
                else:
                    no_new_count = 0
                
                # Scroll the INTERNAL container
                try:
                    self.page.evaluate("""
                        const el = document.querySelector('#scrollableDiv');
                        if (el) {
                            el.scrollBy(0, 400);
                        } else {
                            window.scrollBy(0, 400);
                        }
                    """)
                except:
                    pass
                    
                human_delay(1, 2)
                scroll_count += 1
                if scroll_count % 5 == 0:
                    logger.info(f"Progress: {scroll_count} scrolls, {len(jobs_dict)} jobs found...")

            # Accumulate in self.jobs_dict
            self.jobs_dict.update(jobs_dict)
            return jobs_dict

        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            return {}

    def save_results(self):
        """Saves accumulated results to JSON and logs activity."""
        try:
            jobs = list(self.jobs_dict.values())
            logger.info(f"Final results: {len(jobs)} unique jobs extracted.")
            
            # Save to JSON
            with open("jobs.json", "w") as f:
                json.dump(jobs, f, indent=4)
            logger.info("Saved all results to jobs.json")
            
            # Log activity to WBL backend
            if len(jobs) > 0:
                from utils import get_logs
                self.activity_logger.log_activity(
                    activity_count=len(jobs),
                    notes=get_logs()
                )
        except Exception as e:
            logger.error(f"Failed to save/log results: {e}")

    def stop(self):
        """Stops the browser session."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        logger.info("Extractor stopped.")

def main():
    extractor = JobExtractor()
    try:
        extractor.start()
        extractor.login()
        
        for keyword in config.SEARCH_KEYWORDS:
            logger.info(f"--- Processing Keyword: {keyword} ---")
            extractor.search_jobs(keyword)
            extractor.extract_jobs()
            human_delay(3, 5)
            
        extractor.save_results()
    finally:
        extractor.stop()

if __name__ == "__main__":
    main()
