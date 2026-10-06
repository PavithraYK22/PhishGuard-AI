import re
import socket
from urllib.parse import urlparse, urljoin

import requests
from bs4 import BeautifulSoup


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/140.0 Safari/537.36"
)


def normalize_url(url):
    """Make sure the URL has a scheme."""
    url = url.strip()

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    return url


def is_ip_address(hostname):
    """Check whether the domain is an IPv4 address."""
    if not hostname:
        return 0

    try:
        socket.inet_aton(hostname)

        parts = hostname.split(".")

        if len(parts) == 4:
            return 1

    except socket.error:
        pass

    return 0


def count_subdomains(hostname):
    """Count subdomains approximately."""

    if not hostname:
        return 0

    if is_ip_address(hostname):
        return 0

    parts = hostname.split(".")

    if len(parts) <= 2:
        return 0

    return len(parts) - 2


def extract_url_features(url):
    """Extract the 17 URL-based features."""

    parsed = urlparse(url)

    hostname = parsed.hostname or ""
    url_lower = url.lower()

    url_length = len(url)

    domain_length = len(hostname)

    is_domain_ip = is_ip_address(hostname)

    no_of_subdomain = count_subdomains(hostname)

    # -----------------------------
    # Obfuscation
    # -----------------------------

    obfuscation_patterns = [
        "%40",
        "%2f",
        "%2e",
        "%3f",
        "%3d",
        "%26",
        "%5c",
        "\\",
        "@",
    ]

    obfuscated_chars = 0

    for pattern in obfuscation_patterns:
        obfuscated_chars += url_lower.count(pattern)

    has_obfuscation = (
        1 if obfuscated_chars > 0 else 0
    )

    obfuscation_ratio = (
        obfuscated_chars / url_length
        if url_length > 0
        else 0
    )

    # -----------------------------
    # Character statistics
    # -----------------------------

    no_of_letters = sum(
        char.isalpha()
        for char in url
    )

    letter_ratio = (
        no_of_letters / url_length
        if url_length > 0
        else 0
    )

    no_of_digits = sum(
        char.isdigit()
        for char in url
    )

    digit_ratio = (
        no_of_digits / url_length
        if url_length > 0
        else 0
    )

    no_of_equals = url.count("=")

    no_of_qmark = url.count("?")

    no_of_ampersand = url.count("&")

    # -----------------------------
    # Special characters
    # -----------------------------

    allowed = set(
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "0123456789"
        "/:._-"
    )

    other_special_chars = sum(
        1
        for char in url
        if char not in allowed
    )

    special_char_ratio = (
        other_special_chars / url_length
        if url_length > 0
        else 0
    )

    # -----------------------------
    # HTTPS
    # -----------------------------

    is_https = (
        1
        if parsed.scheme.lower() == "https"
        else 0
    )

    return {
        "URLLength": url_length,
        "DomainLength": domain_length,
        "IsDomainIP": is_domain_ip,
        "NoOfSubDomain": no_of_subdomain,
        "HasObfuscation": has_obfuscation,
        "NoOfObfuscatedChar": obfuscated_chars,
        "ObfuscationRatio": obfuscation_ratio,
        "NoOfLettersInURL": no_of_letters,
        "LetterRatioInURL": letter_ratio,
        "NoOfDegitsInURL": no_of_digits,
        "DegitRatioInURL": digit_ratio,
        "NoOfEqualsInURL": no_of_equals,
        "NoOfQMarkInURL": no_of_qmark,
        "NoOfAmpersandInURL": no_of_ampersand,
        "NoOfOtherSpecialCharsInURL": other_special_chars,
        "SpacialCharRatioInURL": special_char_ratio,
        "IsHTTPS": is_https,
    }


def get_webpage(url):
    """Download the webpage."""

    try:
        response = requests.get(
            url,
            headers={
                "User-Agent": USER_AGENT
            },
            timeout=10,
            allow_redirects=True,
        )

        return response

    except requests.RequestException:
        return None


def count_redirects(response):
    """Count HTTP redirects."""

    if response is None:
        return 0

    try:
        return len(response.history)

    except Exception:
        return 0


def count_self_redirects(response):
    """Count redirects that stay on the same domain."""

    if response is None:
        return 0

    try:
        final_domain = urlparse(
            response.url
        ).hostname

        count = 0

        for redirect in response.history:

            redirect_domain = urlparse(
                redirect.url
            ).hostname

            if (
                redirect_domain
                and final_domain
                and redirect_domain == final_domain
            ):
                count += 1

        return count

    except Exception:
        return 0


def has_favicon(soup, html):
    """Check for favicon."""

    if soup is None:
        return 0

    icons = soup.find_all(
        "link",
        href=True
    )

    for link in icons:

        rel = link.get(
            "rel",
            []
        )

        if isinstance(rel, list):
            rel_text = " ".join(
                rel
            ).lower()

        else:
            rel_text = str(
                rel
            ).lower()

        if "icon" in rel_text:
            return 1

        href = str(
            link.get(
                "href",
                ""
            )
        ).lower()

        if "favicon" in href:
            return 1

    if "favicon" in html.lower():
        return 1

    return 0


def has_description(soup):
    """Check for meta description."""

    if soup is None:
        return 0

    description = soup.find(
        "meta",
        attrs={
            "name": re.compile(
                "^description$",
                re.I
            )
        }
    )

    return (
        1
        if description
        else 0
    )


def count_popups(html):
    """Count common JavaScript popup patterns."""

    html_lower = html.lower()

    patterns = [
        "window.open",
        "alert(",
        "prompt(",
        "confirm(",
    ]

    count = 0

    for pattern in patterns:
        count += html_lower.count(
            pattern
        )

    return count


def count_iframes(soup):
    """Count iframe elements."""

    if soup is None:
        return 0

    return len(
        soup.find_all(
            "iframe"
        )
    )


def has_external_form_submit(
    soup,
    page_url
):
    """Check whether a form submits to another domain."""

    if soup is None:
        return 0

    page_domain = urlparse(
        page_url
    ).hostname

    forms = soup.find_all(
        "form"
    )

    for form in forms:

        action = form.get(
            "action",
            ""
        ).strip()

        if not action:
            continue

        try:
            absolute_action = urljoin(
                page_url,
                action
            )

            action_domain = urlparse(
                absolute_action
            ).hostname

            if (
                action_domain
                and page_domain
                and action_domain != page_domain
            ):
                return 1

        except Exception:
            continue

    return 0


def has_social_network(soup):
    """Detect common social-network links."""

    if soup is None:
        return 0

    social_domains = [
        "facebook.com",
        "instagram.com",
        "twitter.com",
        "x.com",
        "linkedin.com",
        "youtube.com",
        "tiktok.com",
        "pinterest.com",
    ]

    links = soup.find_all(
        "a",
        href=True
    )

    for link in links:

        href = link.get(
            "href",
            ""
        ).lower()

        for domain in social_domains:

            if domain in href:
                return 1

    return 0


def has_submit_button(soup):
    """Check for submit/login buttons."""

    if soup is None:
        return 0

    buttons = soup.find_all(
        ["button", "input"]
    )

    for button in buttons:

        tag_type = str(
            button.get(
                "type",
                ""
            )
        ).lower()

        value = str(
            button.get(
                "value",
                ""
            )
        ).lower()

        text = button.get_text(
            strip=True
        ).lower()

        combined = (
            tag_type
            + " "
            + value
            + " "
            + text
        )

        if (
            "submit" in combined
            or "login" in combined
            or "sign in" in combined
        ):
            return 1

    return 0


def has_hidden_fields(soup):
    """Check for hidden form fields."""

    if soup is None:
        return 0

    hidden_fields = soup.find_all(
        "input",
        attrs={
            "type": re.compile(
                "^hidden$",
                re.I
            )
        }
    )

    return (
        1
        if hidden_fields
        else 0
    )


def has_password_field(soup):
    """Check for password input."""

    if soup is None:
        return 0

    password_fields = soup.find_all(
        "input",
        attrs={
            "type": re.compile(
                "^password$",
                re.I
            )
        }
    )

    return (
        1
        if password_fields
        else 0
    )


def keyword_present(
    html,
    keywords
):
    """Check whether any keyword appears in webpage."""

    html_lower = html.lower()

    for keyword in keywords:

        if keyword in html_lower:
            return 1

    return 0


def has_copyright(html):
    """Detect copyright information."""

    html_lower = html.lower()

    patterns = [
        "copyright",
        "©",
        "&copy;",
    ]

    for pattern in patterns:

        if pattern in html_lower:
            return 1

    return 0


def count_images(soup):
    """Count image elements."""

    if soup is None:
        return 0

    return len(
        soup.find_all(
            "img"
        )
    )


def count_css(soup):
    """Count CSS references."""

    if soup is None:
        return 0

    count = 0

    for link in soup.find_all(
        "link",
        href=True
    ):

        rel = link.get(
            "rel",
            []
        )

        if isinstance(rel, list):
            rel_text = " ".join(
                rel
            ).lower()

        else:
            rel_text = str(
                rel
            ).lower()

        if "stylesheet" in rel_text:
            count += 1

    count += len(
        soup.find_all(
            "style"
        )
    )

    return count


def count_javascript(soup):
    """Count JavaScript elements."""

    if soup is None:
        return 0

    return len(
        soup.find_all(
            "script"
        )
    )


def count_link_features(
    soup,
    page_url
):
    """Count self, empty and external references."""

    if soup is None:
        return 0, 0, 0

    page_domain = urlparse(
        page_url
    ).hostname

    self_refs = 0
    empty_refs = 0
    external_refs = 0

    links = soup.find_all(
        "a",
        href=True
    )

    for link in links:

        href = link.get(
            "href",
            ""
        ).strip()

        # Empty references
        if (
            href == ""
            or href == "#"
            or href.lower().startswith(
                "javascript:"
            )
        ):
            empty_refs += 1
            continue

        try:

            absolute_url = urljoin(
                page_url,
                href
            )

            parsed_link = urlparse(
                absolute_url
            )

            link_domain = (
                parsed_link.hostname
            )

            if (
                link_domain
                and page_domain
                and link_domain == page_domain
            ):
                self_refs += 1

            elif link_domain:
                external_refs += 1

        except Exception:
            continue

    return (
        self_refs,
        empty_refs,
        external_refs
    )


def extract_webpage_features(
    url,
    response
):
    """Extract the 21 webpage features."""

    if response is None:

        return {
            "HasFavicon": 0,
            "NoOfURLRedirect": 0,
            "NoOfSelfRedirect": 0,
            "HasDescription": 0,
            "NoOfPopup": 0,
            "NoOfiFrame": 0,
            "HasExternalFormSubmit": 0,
            "HasSocialNet": 0,
            "HasSubmitButton": 0,
            "HasHiddenFields": 0,
            "HasPasswordField": 0,
            "Bank": 0,
            "Pay": 0,
            "Crypto": 0,
            "HasCopyrightInfo": 0,
            "NoOfImage": 0,
            "NoOfCSS": 0,
            "NoOfJS": 0,
            "NoOfSelfRef": 0,
            "NoOfEmptyRef": 0,
            "NoOfExternalRef": 0,
        }

    html = response.text

    try:

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

    except Exception:

        soup = None

    (
        no_of_self_ref,
        no_of_empty_ref,
        no_of_external_ref
    ) = count_link_features(
        soup,
        response.url
    )

    bank_keywords = [
        "bank",
        "banking",
        "account number",
        "net banking",
        "credit card",
        "debit card",
    ]

    pay_keywords = [
        "payment",
        "pay now",
        "checkout",
        "transaction",
        "upi",
        "paypal",
    ]

    crypto_keywords = [
        "bitcoin",
        "crypto",
        "cryptocurrency",
        "ethereum",
        "wallet",
    ]

    return {

        "HasFavicon": has_favicon(
            soup,
            html
        ),

        "NoOfURLRedirect": count_redirects(
            response
        ),

        "NoOfSelfRedirect": count_self_redirects(
            response
        ),

        "HasDescription": has_description(
            soup
        ),

        "NoOfPopup": count_popups(
            html
        ),

        "NoOfiFrame": count_iframes(
            soup
        ),

        "HasExternalFormSubmit":
            has_external_form_submit(
                soup,
                response.url
            ),

        "HasSocialNet":
            has_social_network(
                soup
            ),

        "HasSubmitButton":
            has_submit_button(
                soup
            ),

        "HasHiddenFields":
            has_hidden_fields(
                soup
            ),

        "HasPasswordField":
            has_password_field(
                soup
            ),

        "Bank":
            keyword_present(
                html,
                bank_keywords
            ),

        "Pay":
            keyword_present(
                html,
                pay_keywords
            ),

        "Crypto":
            keyword_present(
                html,
                crypto_keywords
            ),

        "HasCopyrightInfo":
            has_copyright(
                html
            ),

        "NoOfImage":
            count_images(
                soup
            ),

        "NoOfCSS":
            count_css(
                soup
            ),

        "NoOfJS":
            count_javascript(
                soup
            ),

        "NoOfSelfRef":
            no_of_self_ref,

        "NoOfEmptyRef":
            no_of_empty_ref,

        "NoOfExternalRef":
            no_of_external_ref,
    }


def get_live_features(url):
    """
    Main feature extraction function.

    Input:
        URL

    Output:
        Dictionary containing 38 features.
    """

    url = normalize_url(url)

    # Extract URL features
    url_features = extract_url_features(
        url
    )

    # Download webpage
    response = get_webpage(
        url
    )

    # Extract webpage features
    webpage_features = extract_webpage_features(
        url,
        response
    )

    # Combine features
    features = {}

    features.update(
        url_features
    )

    features.update(
        webpage_features
    )

    return features


if __name__ == "__main__":

    test_url = "https://example.com"

    print("Testing URL:")
    print(test_url)

    print("\nExtracting features...")

    features = get_live_features(
        test_url
    )

    print("\n========================================")
    print("LIVE FEATURES V2")
    print("========================================")

    for name, value in features.items():

        print(
            f"{name}: {value}"
        )

    print("\n========================================")
    print("FEATURE COUNT")
    print("========================================")

    print(
        "Total features:",
        len(features)
    )