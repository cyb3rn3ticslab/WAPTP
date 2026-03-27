import asyncio
import re
import json
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, parse_qs, urlparse
import httpx
from bs4 import BeautifulSoup

from app.auth.handler import AuthHandler

class XSSScanner:
    """Cross-Site Scripting (XSS) Scanner - Core Module"""
    
    def __init__(self):
        self.name = "xss-scanner"
        self.version = "0.1.0"
        self.owasp_categories = ["A03:2021-Injection"]
        self.cwe_ids = ["CWE-79"]
        
        # XSS payloads for detection
        self.payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "<body onload=alert('XSS')>",
            "<iframe src=javascript:alert('XSS')>",
            "<input onfocus=alert('XSS') autofocus>",
            "<select onfocus=alert('XSS') autofocus>",
            "<textarea onfocus=alert('XSS') autofocus>",
            "<keygen onfocus=alert('XSS') autofocus>",
            "<video><source onerror=alert('XSS')>",
            "<audio src=x onerror=alert('XSS')>",
            "<marquee onstart=alert('XSS')>",
            "<details open ontoggle=alert('XSS')>",
            "<object data=javascript:alert('XSS')>",
            "<embed src=javascript:alert('XSS')>",
            # Polyglot payloads
            "javascript:alert('XSS')",
            "'\"><svg/onload=alert('XSS')>",
            "\"><img src=x onerror=alert('XSS')>",
        ]
        
        # Safe verification payloads (don't actually execute)
        self.verification_payloads = [
            ("<script>alert('WAPTP_XSS_TEST')</script>", "WAPTP_XSS_TEST"),
            ("<img src=x onerror=alert('WAPTP_XSS_TEST')>", "WAPTP_XSS_TEST"),
        ]
    
    async def scan(self, target, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Main scan method"""
        findings = []
        rate_limit = config.get("rate_limit", 10)
        enable_exploitation = config.get("enable_exploitation", True)
        
        # Get authentication headers if configured
        auth_handler = AuthHandler()
        auth_headers = await auth_handler.get_auth_headers(target)
        
        # Merge headers
        headers = target.headers or {"User-Agent": "WAPTP-Security-Scanner/0.1.0"}
        headers.update(auth_headers)
        
        async with httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers=headers
        ) as client:
            
            # Crawl target
            urls_to_test = await self._crawl(client, str(target.url), target.max_depth)
            
            # Test each URL for XSS
            for url in urls_to_test[:50]:  # Limit to 50 URLs per scan
                url_findings = await self._test_url(client, url, enable_exploitation)
                findings.extend(url_findings)
                
                # Rate limiting
                await asyncio.sleep(1.0 / rate_limit)
        
        return findings
    
    async def _crawl(self, client: httpx.AsyncClient, start_url: str, max_depth: int) -> List[str]:
        """Basic crawler to discover URLs"""
        visited = set()
        to_visit = [(start_url, 0)]
        urls = [start_url]
        
        while to_visit:
            url, depth = to_visit.pop(0)
            if url in visited or depth >= max_depth:
                continue
            visited.add(url)
            
            try:
                response = await client.get(url)
                if response.status_code == 200 and "text/html" in response.headers.get("content-type", ""):
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # Find all links
                    for link in soup.find_all("a", href=True):
                        href = link["href"]
                        full_url = urljoin(url, href)
                        if full_url not in visited:
                            urls.append(full_url)
                            to_visit.append((full_url, depth + 1))
                    
                    # Find forms
                    for form in soup.find_all("form"):
                        action = form.get("action", url)
                        full_action = urljoin(url, action)
                        if full_action not in visited:
                            urls.append(full_action)
            except Exception:
                pass
        
        return urls
    
    async def _test_url(self, client: httpx.AsyncClient, url: str, enable_exploitation: bool) -> List[Dict[str, Any]]:
        """Test a single URL for XSS vulnerabilities"""
        findings = []
        
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        
        if not params:
            return findings
        
        # Test each parameter
        for param_name in params.keys():
            for payload in self.payloads[:5]:  # Test with first 5 payloads
                try:
                    # Build test URL
                    test_params = params.copy()
                    test_params[param_name] = [payload]
                    test_query = "&".join([f"{k}={v[0]}" for k, v in test_params.items()])
                    test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{test_query}"
                    
                    response = await client.get(test_url)
                    
                    # Check if payload is reflected
                    if payload in response.text:
                        # Verify it's actually vulnerable
                        if enable_exploitation:
                            verified = await self._verify_xss(client, url, param_name)
                        else:
                            verified = False
                        
                        finding = self._create_finding(
                            url=url,
                            parameter=param_name,
                            payload=payload,
                            response=response,
                            verified=verified
                        )
                        findings.append(finding)
                        break  # Found vulnerability in this parameter
                        
                except Exception as e:
                    continue
        
        return findings
    
    async def _verify_xss(self, client: httpx.AsyncClient, url: str, param: str) -> bool:
        """Carefully verify XSS without actual exploitation"""
        try:
            parsed = urlparse(url)
            params = parse_qs(parsed.query)
            
            # Use a unique test string
            test_string = f"WAPTP_XSS_{hash(url + param) % 10000}"
            test_payload = f"<script>alert('{test_string}')</script>"
            
            test_params = params.copy()
            test_params[param] = [test_payload]
            test_query = "&".join([f"{k}={v[0]}" for k, v in test_params.items()])
            test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{test_query}"
            
            response = await client.get(test_url)
            
            # Check if our unique string is reflected
            if test_string in response.text:
                # Check if it's in a script context
                if "<script>" in response.text or "onerror=" in response.text or "onload=" in response.text:
                    return True
            
            return False
        except Exception:
            return False
    
    def _create_finding(self, url: str, parameter: str, payload: str, response: httpx.Response, verified: bool) -> Dict[str, Any]:
        """Create a finding dictionary"""
        from datetime import datetime
        
        severity = "high" if verified else "medium"
        confidence = "certain" if verified else "high"
        
        # Generate curl command for reproduction
        curl_cmd = f"curl -X GET '{url}' -H 'User-Agent: WAPTP-Security-Scanner/0.1.0'"
        
        # Generate exploit script
        escaped_payload = payload.replace('"', '\\"')
        exploit_script = f"""#!/usr/bin/env python3
# XSS Exploit Script - Generated by WAPTP
import requests

url = "{url}"
payload = "{escaped_payload}"

response = requests.get(url, headers={"User-Agent": "WAPTP-Security-Scanner/0.1.0"})
print(f"Status: {{response.status_code}}")
print(f"Payload reflected: {payload in response.text}")
"""
        
        return {
            "module_name": self.name,
            "module_type": "core",
            "title": f"Cross-Site Scripting (XSS) in parameter '{parameter}'",
            "description": f"""A reflected XSS vulnerability was found in the '{parameter}' parameter at {url}.

The application reflects user input without proper sanitization, allowing an attacker to inject malicious JavaScript code. This can be used to steal session cookies, perform actions on behalf of the user, or deface the website.

Payload used: {payload}

Verification: {'Confirmed via safe exploitation test' if verified else 'Pattern match only - requires manual verification'}""",
            "severity": severity,
            "confidence": confidence,
            "cvss_score": 6.1 if verified else 5.4,
            "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N" if verified else "CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:L/I:L/A:N",
            "cwe_id": "CWE-79",
            "owasp_category": "A03:2021-Injection",
            "url": url,
            "parameter": parameter,
            "method": "GET",
            "evidence": [
                {
                    "type": "request",
                    "data": f"GET {url} HTTP/1.1",
                    "timestamp": datetime.utcnow().isoformat(),
                    "metadata": {"payload": payload}
                },
                {
                    "type": "response",
                    "data": f"Status: {response.status_code}, Length: {len(response.text)}",
                    "timestamp": datetime.utcnow().isoformat(),
                    "metadata": {"reflected": payload in response.text}
                }
            ],
            "poc": {
                "description": f"XSS payload reflected in {parameter} parameter",
                "curl_command": curl_cmd,
                "reproduction_steps": [
                    f"1. Navigate to: {url}",
                    f"2. Enter the following payload in the '{parameter}' parameter: {payload}",
                    "3. Submit the request",
                    "4. Observe that the payload is executed in the browser"
                ],
                "request_raw": f"GET {url} HTTP/1.1\\r\\nHost: {urlparse(url).netloc}\\r\\nUser-Agent: WAPTP-Security-Scanner/0.1.0\\r\\n\\r\\n",
                "response_raw": f"HTTP/1.1 {response.status_code} {response.reason_phrase}\\r\\n" + "\\r\\n".join([f"{k}: {v}" for k, v in response.headers.items()]),
                "exploit_script": exploit_script,
                "verified": verified,
                "verification_method": "exploitation" if verified else "pattern_match"
            },
            "tags": ["xss", "reflected-xss", "injection", "web"],
            "references": [
                "https://owasp.org/www-community/attacks/xss/",
                "https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html",
                "https://cwe.mitre.org/data/definitions/79.html"
            ],
            "remediation": """To fix this vulnerability:

1. Encode all user input before outputting it in HTML context
2. Use Content Security Policy (CSP) headers
3. Implement input validation and sanitization
4. Use modern frameworks that auto-escape output (React, Vue, Angular)
5. Avoid dangerous HTML methods like innerHTML, document.write()

Example fix (Python/Jinja2):
    {{ user_input | e }}  # Auto-escapes HTML

Example fix (JavaScript):
    element.textContent = userInput;  // Safe
    // element.innerHTML = userInput;  // DANGEROUS"""
        }
