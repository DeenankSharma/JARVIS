import urllib.parse
import webbrowser
from langchain_core.tools import tool
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@tool
def google_search_tool(query: str, mode: str = "headless") -> str:
    """Performs a Google search in two distinct modes: 'headless' and 'ui'.
    
    Args:
        query: The search term or question.
        mode: Search mode: 'headless' (scrapes in the background and summarizes results) 
              or 'ui' (opens the default web browser to the search results). Defaults to 'headless'.
    """
    try:
        # Sanitize query
        encoded_query = urllib.parse.quote_plus(query)
        search_url = f"https://www.google.com/search?q={encoded_query}"
        
        if mode.lower() == "ui":
            # UI-based mode: Open the default system browser
            webbrowser.open(search_url)
            return f"Successfully opened the search results for '{query}' in your default web browser."
            
        elif mode.lower() == "headless":
            # Headless mode: Use Selenium to scrape results in the background
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            # Set a realistic user agent to avoid CAPTCHA triggers
            chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            driver = webdriver.Chrome(options=chrome_options)
            try:
                driver.get(search_url)
                
                # Wait for search results container to load
                # Google standard search result div is typically 'div.g' or ID 'search'
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.g"))
                )
                
                elements = driver.find_elements(By.CSS_SELECTOR, "div.g")
                results = []
                
                for el in elements[:5]:  # Get top 5 results
                    try:
                        # Find title and link
                        h3_elem = el.find_element(By.CSS_SELECTOR, "h3")
                        link_elem = el.find_element(By.CSS_SELECTOR, "a")
                        title = h3_elem.text
                        link = link_elem.get_attribute("href")
                        
                        # Find snippet (Google snippet is typically in 'div.VwiC3b')
                        snippet = ""
                        try:
                            snippet_elem = el.find_element(By.CSS_SELECTOR, "div.VwiC3b")
                            snippet = snippet_elem.text
                        except Exception:
                            # Fallback snippet search
                            try:
                                snippet_elem = el.find_element(By.CSS_SELECTOR, "span")
                                snippet = snippet_elem.text
                            except Exception:
                                pass
                        
                        if title and link:
                            results.append(f"Title: {title}\nLink: {link}\nSnippet: {snippet}\n")
                    except Exception:
                        continue
                        
                if not results:
                    # Alternative selector search if Google changed page structures
                    body_text = driver.find_element(By.TAG_NAME, "body").text[:1000]
                    return f"Google search loaded but could not parse standard structured results. Body sample:\n{body_text}"
                    
                summary = f"Scraped results for query: '{query}':\n\n" + "\n".join(results)
                return summary
                
            finally:
                driver.quit()
        else:
            return f"Invalid search mode '{mode}'. Please specify 'headless' or 'ui'."
            
    except Exception as e:
        return f"Error executing Google search tool: {str(e)}"
