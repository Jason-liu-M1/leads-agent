"""Scraping service — uses Playwright headless browser to crawl company websites."""

import json
import logging
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ScrapedContent:
    """Structured content scraped from a company website."""

    homepage_text: str = ""
    about_text: str = ""
    pages_crawled: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


class ScrapingService:
    """Service for scraping company websites using Playwright."""

    async def scrape_company_website(self, url: str) -> ScrapedContent:
        """Scrape a company's website for background information.

        Crawls the homepage and About page, extracting visible text content.

        Args:
            url: The company website URL to scrape.

        Returns:
            ScrapedContent with extracted text and metadata.
        """
        result = ScrapedContent()

        if not url:
            result.errors.append("No URL provided")
            return result

        # Normalize URL
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        # Check if Playwright is available
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            logger.warning("Playwright not installed, using demo fallback")
            result.errors.append("Playwright not available, using demo data")
            result.homepage_text = self._mock_homepage_text(url)
            result.about_text = self._mock_about_text(url)
            result.pages_crawled = [url, url + "/about"]
            return result

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()

                # Set reasonable timeout
                page.set_default_timeout(15000)

                # Scrape homepage
                homepage_text = await self._scrape_page(page, url)
                if homepage_text:
                    result.homepage_text = homepage_text
                    result.pages_crawled.append(url)
                else:
                    result.errors.append(f"Failed to scrape homepage: {url}")

                # Try to find and scrape About page
                about_url = await self._find_about_page(page, url)
                if about_url:
                    about_text = await self._scrape_page(page, about_url)
                    if about_text:
                        result.about_text = about_text
                        result.pages_crawled.append(about_url)

                await browser.close()

        except Exception as e:
            logger.error("Scraping error for %s: %s", url, str(e))
            result.errors.append(f"Scraping error: {str(e)}")
            # Fallback to demo data on error
            result.homepage_text = self._mock_homepage_text(url)
            result.about_text = self._mock_about_text(url)

        return result

    @staticmethod
    def _mock_homepage_text(url: str) -> str:
        """Return mock homepage content for demo mode."""
        return f"""Welcome to our company website at {url}.
We are a leading distributor of laptop accessories and computer peripherals.
Our product range includes laptop sleeves, cases, bags, docking stations, and protective accessories.
We serve B2B clients across multiple countries with premium quality products.
Contact us for wholesale inquiries and partnership opportunities.
"""

    @staticmethod
    def _mock_about_text(url: str) -> str:
        """Return mock about page content for demo mode."""
        return f"""About Us
Founded in 2010, we have grown to become a trusted partner for businesses seeking quality laptop accessories.
Our headquarters are located in a major business district.
With 50-200 employees, we maintain strong relationships with manufacturers worldwide.
Our procurement team is always looking for innovative products to add to our catalog.
Key Contacts: Procurement Manager (procurement@example.com)
"""

    async def _scrape_page(self, page, url: str) -> str:
        """Scrape visible text from a single page.

        Args:
            page: Playwright page object.
            url: URL to navigate to.

        Returns:
            Extracted text content from the page.
        """
        try:
            await page.goto(url, wait_until="domcontentloaded")
            # Extract visible text
            text_content = await page.evaluate("""
                () => {
                    const body = document.body;
                    if (!body) return '';
                    // Remove script and style elements
                    const scripts = body.querySelectorAll('script, style, nav, footer, header');
                    scripts.forEach(el => el.remove());
                    return body.innerText.substring(0, 15000);
                }
            """)
            return text_content.strip() if text_content else ""
        except Exception as e:
            logger.warning("Failed to scrape page %s: %s", url, str(e))
            return ""

    async def _find_about_page(self, page, base_url: str) -> Optional[str]:
        """Find the About page URL from the homepage.

        Args:
            page: Playwright page object (already on homepage).
            base_url: The base URL of the website.

        Returns:
            URL of the About page if found, None otherwise.
        """
        about_patterns = ["about", "about-us", "company", "who-we-are", "our-story"]

        try:
            links = await page.evaluate("""
                () => {
                    const links = Array.from(document.querySelectorAll('a[href]'));
                    return links.map(a => ({ href: a.href, text: a.textContent.toLowerCase() }));
                }
            """)

            for link in links:
                href = link.get("href", "")
                text = link.get("text", "")
                for pattern in about_patterns:
                    if pattern in text or pattern in href.lower():
                        # Ensure it's a valid URL
                        if href.startswith("http"):
                            return href
                        elif href.startswith("/"):
                            from urllib.parse import urljoin
                            return urljoin(base_url, href)
        except Exception as e:
            logger.warning("Error finding about page: %s", str(e))

        return None
