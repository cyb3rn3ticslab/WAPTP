import asyncio
from typing import Dict, Any, Optional
from urllib.parse import urljoin
import httpx
from playwright.async_api import async_playwright

class AuthHandler:
    """Handle various authentication methods for authenticated scanning"""
    
    def __init__(self):
        self.sessions: Dict[str, Any] = {}
    
    async def authenticate(self, target_url: str, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """
        Authenticate using the provided configuration
        Returns headers/cookies for authenticated requests
        """
        auth_type = auth_config.get('type', 'none')
        
        if auth_type == 'none':
            return {}
        
        elif auth_type == 'basic':
            return await self._basic_auth(auth_config)
        
        elif auth_type == 'bearer':
            return await self._bearer_auth(auth_config)
        
        elif auth_type == 'api_key':
            return await self._api_key_auth(auth_config)
        
        elif auth_type == 'cookie':
            return await self._cookie_auth(auth_config)
        
        elif auth_type == 'form':
            return await self._form_auth(target_url, auth_config)
        
        elif auth_type == 'oauth':
            return await self._oauth_auth(auth_config)
        
        else:
            raise ValueError(f"Unsupported auth type: {auth_type}")
    
    async def _basic_auth(self, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """HTTP Basic Authentication"""
        import base64
        
        username = auth_config.get('username', '')
        password = auth_config.get('password', '')
        
        credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
        
        return {
            'Authorization': f'Basic {credentials}'
        }
    
    async def _bearer_auth(self, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """Bearer Token Authentication"""
        token = auth_config.get('token', '')
        
        return {
            'Authorization': f'Bearer {token}'
        }
    
    async def _api_key_auth(self, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """API Key Authentication"""
        key = auth_config.get('key', '')
        header_name = auth_config.get('header_name', 'X-API-Key')
        
        return {
            header_name: key
        }
    
    async def _cookie_auth(self, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """Cookie-based Authentication"""
        cookies = auth_config.get('cookies', {})
        
        cookie_string = '; '.join([f"{k}={v}" for k, v in cookies.items()])
        
        return {
            'Cookie': cookie_string
        }
    
    async def _form_auth(self, target_url: str, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """
        Form-based Authentication using Playwright
        This handles JavaScript-heavy login forms
        """
        login_url = auth_config.get('login_url')
        username = auth_config.get('username', '')
        password = auth_config.get('password', '')
        username_field = auth_config.get('username_field', 'username')
        password_field = auth_config.get('password_field', 'password')
        submit_selector = auth_config.get('submit_selector', 'button[type="submit"]')
        success_indicator = auth_config.get('success_indicator')  # URL or element that indicates successful login
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()
            
            try:
                # Navigate to login page
                await page.goto(login_url or urljoin(target_url, '/login'))
                
                # Fill in credentials
                await page.fill(f'[name="{username_field}"]', username)
                await page.fill(f'[name="{password_field}"]', password)
                
                # Submit form
                await page.click(submit_selector)
                
                # Wait for navigation or success indicator
                if success_indicator:
                    if success_indicator.startswith('/'):
                        await page.wait_for_url(f"**{success_indicator}")
                    else:
                        await page.wait_for_selector(success_indicator)
                else:
                    await page.wait_for_load_state('networkidle')
                
                # Extract cookies
                cookies = await context.cookies()
                cookie_dict = {c['name']: c['value'] for c in cookies}
                
                # Extract localStorage/sessionStorage if needed
                storage = await page.evaluate("""() => {
                    return {
                        localStorage: Object.fromEntries(Object.entries(localStorage)),
                        sessionStorage: Object.fromEntries(Object.entries(sessionStorage))
                    };
                }""")
                
                await browser.close()
                
                # Build cookie header
                cookie_string = '; '.join([f"{k}={v}" for k, v in cookie_dict.items()])
                
                headers = {'Cookie': cookie_string}
                
                # Add any auth tokens from storage
                if storage['localStorage'].get('token'):
                    headers['Authorization'] = f"Bearer {storage['localStorage']['token']}"
                
                return headers
                
            except Exception as e:
                await browser.close()
                raise Exception(f"Form authentication failed: {str(e)}")
    
    async def _oauth_auth(self, auth_config: Dict[str, Any]) -> Dict[str, str]:
        """OAuth 2.0 Authentication"""
        import httpx
        
        token_url = auth_config.get('token_url', '')
        client_id = auth_config.get('client_id', '')
        client_secret = auth_config.get('client_secret', '')
        scope = auth_config.get('scope', '')
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                token_url,
                data={
                    'grant_type': 'client_credentials',
                    'client_id': client_id,
                    'client_secret': client_secret,
                    'scope': scope,
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"OAuth authentication failed: {response.text}")
            
            token_data = response.json()
            access_token = token_data.get('access_token')
            
            return {
                'Authorization': f"Bearer {access_token}"
            }
    
    async def get_auth_headers(self, target) -> Dict[str, str]:
        """Get authentication headers for a target"""
        if not target.auth_config:
            return {}
        
        return await self.authenticate(target.url, target.auth_config)
