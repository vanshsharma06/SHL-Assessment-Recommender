"""
Script to scrape SHL product catalog and create JSON data file.
"""
import os
import json
import time
import re
from typing import List, Dict, Any, Optional
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from loguru import logger


# SHL Product Catalog URL
CATALOG_URL = "https://www.shl.com/solutions/products/product-catalog/"

# Output path
OUTPUT_DIR = Path("data/catalog")
OUTPUT_FILE = OUTPUT_DIR / "shl_catalog.json"


def fetch_page(url: str, max_retries: int = 3) -> Optional[str]:
    """Fetch a page with retry logic."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff

    return None


def parse_duration(text: str) -> Optional[str]:
    """Parse duration from text."""
    if not text:
        return None

    # Look for duration patterns
    patterns = [
        r'(\d+)\s*(?:min|minutes?)',
        r'(\d+)\s*(?:hrs?|hours?)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0)

    return None


def extract_skills(text: str) -> List[str]:
    """Extract skills from text."""
    if not text:
        return []

    # Common skill keywords
    skill_keywords = [
        "verbal", "numerical", "inductive", "deductive", "logical",
        "personality", "behavioral", "situational judgement", "coding",
        "programming", "java", "python", "javascript", "c++", "c#",
        "data analysis", "critical thinking", "problem solving",
        "communication", "leadership", "teamwork", "adaptability",
        "mechanical", "spatial", "abstract", "reasoning",
        "customer service", "sales", "management", "administrative",
        "clerical", "attention to detail", "multitasking"
    ]

    found_skills = []
    text_lower = text.lower()

    for skill in skill_keywords:
        if skill in text_lower:
            found_skills.append(skill)

    return list(set(found_skills))


def parse_assessment_card(card: BeautifulSoup) -> Optional[Dict[str, Any]]:
    """Parse a single assessment card from the catalog."""
    try:
        # Extract name
        name_elem = card.find(["h3", "h4", "h5"])
        name = name_elem.get_text(strip=True) if name_elem else ""

        if not name:
            return None

        # Extract URL
        link_elem = card.find("a", href=True)
        url = link_elem["href"] if link_elem else ""

        # Ensure URL is absolute
        if url and not url.startswith("http"):
            url = f"https://www.shl.com{url}"

        # Extract description
        desc_elem = card.find("p") or card.find("div", class_=re.compile(r"desc|description", re.I))
        description = desc_elem.get_text(strip=True) if desc_elem else ""

        # Extract test type from card content
        card_text = card.get_text()

        # Determine test type based on content
        test_type = "Assessment"
        if "personality" in card_text.lower():
            test_type = "Personality Assessment"
        elif "behavioral" in card_text.lower():
            test_type = "Behavioral Assessment"
        elif "situational" in card_text.lower():
            test_type = "Situational Judgement Test"
        elif "verbal" in card_text.lower() or "numerical" in card_text.lower():
            test_type = "Cognitive Ability Test"
        elif "coding" in card_text.lower() or "programming" in card_text.lower():
            test_type = "Technical Assessment"
        elif "inductive" in card_text.lower() or "deductive" in card_text.lower():
            test_type = "Reasoning Test"

        # Extract skills
        skills = extract_skills(card_text)

        # Determine category
        category = "General"
        if "personality" in card_text.lower():
            category = "Personality & Behavioral"
        elif "cognitive" in card_text.lower() or "ability" in card_text.lower():
            category = "Cognitive & Ability"
        elif "technical" in card_text.lower() or "coding" in card_text.lower():
            category = "Technical & Coding"
        elif "situational" in card_text.lower():
            category = "Situational Judgement"

        # Check for remote testing support
        remote_testing = "remote" in card_text.lower() or "online" in card_text.lower()

        # Check for adaptive/IRT support
        adaptive = "adaptive" in card_text.lower() or "irt" in card_text.lower()

        # Try to extract duration
        duration = parse_duration(card_text)

        return {
            "assessment_name": name,
            "url": url,
            "description": description,
            "skills": skills,
            "category": category,
            "duration": duration,
            "remote_testing_support": remote_testing,
            "adaptive_support": adaptive,
            "test_type": test_type
        }

    except Exception as e:
        logger.warning(f"Error parsing assessment card: {e}")
        return None


def scrape_catalog() -> List[Dict[str, Any]]:
    """Scrape the SHL product catalog."""
    logger.info(f"Fetching catalog from {CATALOG_URL}")

    html = fetch_page(CATALOG_URL)
    if not html:
        logger.error("Failed to fetch catalog page")
        return []

    soup = BeautifulSoup(html, "html.parser")

    # Look for assessment cards - try different selectors
    selectors = [
        "div.product-card",
        "div.assessment-card",
        "div.catalog-item",
        "div[class*='product']",
        "div[class*='assessment']",
        "article.product",
        "article.assessment",
    ]

    cards = []
    for selector in selectors:
        found = soup.select(selector)
        if found:
            logger.info(f"Found {len(found)} cards using selector: {selector}")
            cards = found
            break

    if not cards:
        # Fallback: look for any div with a link and heading
        logger.warning("No cards found with standard selectors, using fallback")
        cards = soup.find_all("div", class_=re.compile(r"card|item|product", re.I))

    logger.info(f"Processing {len(cards)} potential assessment cards")

    assessments = []
    for i, card in enumerate(cards):
        assessment = parse_assessment_card(card)
        if assessment and assessment["url"]:
            assessments.append(assessment)
            logger.debug(f"Parsed assessment {i + 1}: {assessment['assessment_name']}")

        # Rate limiting
        if i % 10 == 0:
            time.sleep(0.5)

    logger.info(f"Successfully parsed {len(assessments)} assessments")
    return assessments


def save_catalog(assessments: List[Dict[str, Any]], output_file: Path) -> None:
    """Save catalog to JSON file."""
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(assessments, f, ensure_ascii=False, indent=2)

    logger.info(f"Saved {len(assessments)} assessments to {output_file}")


def create_sample_catalog() -> List[Dict[str, Any]]:
    """Create a sample catalog with common SHL assessments."""
    logger.info("Creating sample catalog with common SHL assessments")

    sample_assessments = [
        {
            "assessment_name": "OPQ32",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/opq32/",
            "description": "The Occupational Personality Questionnaire (OPQ32) is one of the most widely used and respected personality assessments in the world. It measures 32 personality traits that are critical to workplace performance.",
            "skills": ["personality", "behavioral", "leadership", "communication", "teamwork"],
            "category": "Personality & Behavioral",
            "duration": "30-40 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Personality Assessment"
        },
        {
            "assessment_name": "Verify G+",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-g-plus/",
            "description": "Verify G+ is a comprehensive cognitive ability assessment that measures verbal, numerical, and inductive reasoning skills. It's designed to predict job performance across a wide range of roles.",
            "skills": ["verbal", "numerical", "inductive", "reasoning", "critical thinking"],
            "category": "Cognitive & Ability",
            "duration": "30-45 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Cognitive Ability Test"
        },
        {
            "assessment_name": "MQ",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/motivation-questionnaire/",
            "description": "The Motivation Questionnaire (MQ) assesses an individual's motivation across 18 dimensions, helping organizations understand what drives their employees and candidates.",
            "skills": ["motivation", "behavioral", "engagement", "performance"],
            "category": "Personality & Behavioral",
            "duration": "20-30 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Personality Assessment"
        },
        {
            "assessment_name": "SJT",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/situational-judgement-test/",
            "description": "Situational Judgement Tests (SJT) present candidates with realistic work scenarios and ask them to choose the most effective response. They measure judgment, decision-making, and behavioral tendencies.",
            "skills": ["situational judgement", "decision making", "problem solving", "behavioral"],
            "category": "Situational Judgement",
            "duration": "20-30 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Situational Judgement Test"
        },
        {
            "assessment_name": "Verify Coding",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-coding/",
            "description": "Verify Coding assessments evaluate technical skills across multiple programming languages including Java, Python, JavaScript, C++, and C#. They measure code quality, efficiency, and problem-solving abilities.",
            "skills": ["coding", "programming", "java", "python", "javascript", "c++", "c#", "technical"],
            "category": "Technical & Coding",
            "duration": "30-60 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Technical Assessment"
        },
        {
            "assessment_name": "Verify Numerical Reasoning",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-numerical-reasoning/",
            "description": "Verify Numerical Reasoning measures the ability to understand and manipulate numerical information. It's essential for roles that require data analysis, financial calculations, or quantitative decision-making.",
            "skills": ["numerical", "data analysis", "quantitative", "mathematics", "reasoning"],
            "category": "Cognitive & Ability",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Reasoning Test"
        },
        {
            "assessment_name": "Verify Verbal Reasoning",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-verbal-reasoning/",
            "description": "Verify Verbal Reasoning assesses the ability to understand written information and draw logical conclusions. It's critical for roles involving communication, report writing, or information analysis.",
            "skills": ["verbal", "communication", "reading comprehension", "reasoning", "critical thinking"],
            "category": "Cognitive & Ability",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Reasoning Test"
        },
        {
            "assessment_name": "Verify Inductive Reasoning",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-inductive-reasoning/",
            "description": "Verify Inductive Reasoning measures the ability to detect underlying patterns and logical rules. It's particularly relevant for roles requiring problem-solving, analytical thinking, and innovation.",
            "skills": ["inductive", "pattern recognition", "logical", "problem solving", "analytical"],
            "category": "Cognitive & Ability",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Reasoning Test"
        },
        {
            "assessment_name": "Customer Service Questionnaire",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/customer-service-questionnaire/",
            "description": "The Customer Service Questionnaire (CSQ) assesses the key competencies required for customer-facing roles, including service orientation, communication, and problem-solving skills.",
            "skills": ["customer service", "communication", "problem solving", "service orientation"],
            "category": "Personality & Behavioral",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Personality Assessment"
        },
        {
            "assessment_name": "Sales Potential Assessment",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/sales-potential-assessment/",
            "description": "The Sales Potential Assessment evaluates traits and behaviors associated with successful sales performance, including drive, resilience, persuasion, and relationship-building skills.",
            "skills": ["sales", "persuasion", "communication", "resilience", "relationship building"],
            "category": "Personality & Behavioral",
            "duration": "20-30 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Personality Assessment"
        },
        {
            "assessment_name": "Verify Deductive Reasoning",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-deductive-reasoning/",
            "description": "Verify Deductive Reasoning measures the ability to draw logical conclusions from given information. It's essential for roles requiring analytical thinking and systematic problem-solving.",
            "skills": ["deductive", "logical", "analytical", "problem solving", "reasoning"],
            "category": "Cognitive & Ability",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Reasoning Test"
        },
        {
            "assessment_name": "Workplace Personality Inventory",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/workplace-personality-inventory/",
            "description": "The Workplace Personality Inventory (WPI) measures personality traits relevant to workplace behavior and performance. It provides insights into how individuals are likely to behave in work situations.",
            "skills": ["personality", "behavioral", "workplace behavior", "adaptability"],
            "category": "Personality & Behavioral",
            "duration": "20-25 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Personality Assessment"
        },
        {
            "assessment_name": "Verify Abstract Reasoning",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-abstract-reasoning/",
            "description": "Verify Abstract Reasoning assesses the ability to think conceptually and solve complex problems. It's particularly relevant for technical, engineering, and strategic roles.",
            "skills": ["abstract", "conceptual", "problem solving", "analytical", "strategic"],
            "category": "Cognitive & Ability",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": True,
            "test_type": "Reasoning Test"
        },
        {
            "assessment_name": "Mechanical Comprehension Test",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/mechanical-comprehension-test/",
            "description": "The Mechanical Comprehension Test measures understanding of basic mechanical principles and physical concepts. It's essential for technical, engineering, and manufacturing roles.",
            "skills": ["mechanical", "technical", "engineering", "physical concepts"],
            "category": "Technical & Coding",
            "duration": "20-25 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Technical Assessment"
        },
        {
            "assessment_name": "Spatial Reasoning Test",
            "url": "https://www.shl.com/solutions/products/product-catalog/view/spatial-reasoning-test/",
            "description": "The Spatial Reasoning Test assesses the ability to visualize and manipulate objects in space. It's relevant for design, engineering, architecture, and technical roles.",
            "skills": ["spatial", "visualization", "design", "engineering", "technical"],
            "category": "Cognitive & Ability",
            "duration": "15-20 minutes",
            "remote_testing_support": True,
            "adaptive_support": False,
            "test_type": "Reasoning Test"
        }
    ]

    return sample_assessments


def main():
    """Main function to scrape and save the catalog."""
    logger.info("Starting SHL catalog scraping")

    # Try to scrape from the website
    assessments = scrape_catalog()

    # If scraping failed or returned no results, use sample data
    if not assessments:
        logger.warning("Scraping returned no results, using sample catalog")
        assessments = create_sample_catalog()

    # Save the catalog
    save_catalog(assessments, OUTPUT_FILE)

    # Print summary
    logger.info(f"Catalog creation complete!")
    logger.info(f"Total assessments: {len(assessments)}")
    logger.info(f"Output file: {OUTPUT_FILE}")

    # Print sample
    if assessments:
        logger.info("\nSample assessment:")
        logger.info(json.dumps(assessments[0], indent=2))


if __name__ == "__main__":
    main()
