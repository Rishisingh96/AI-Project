# """
# Quick test script to demonstrate the Cold Email Agent API
# Run this after starting the server with: python main.py
# """

# import requests
# import json
# from typing import List, Dict

# BASE_URL = "http://localhost:8000"

# # Sample data for testing
# SAMPLE_JD = """
# We are looking for a Senior Python Developer to join our growing team at TechCorp. 
# You will be responsible for designing and implementing scalable backend systems.

# Required Skills:
# - Python 3.8+
# - Django or FastAPI
# - PostgreSQL
# - AWS (EC2, S3, Lambda)
# - Docker & Kubernetes
# - REST API design
# - Git & CI/CD

# Nice to have:
# - React/JavaScript experience
# - Redis caching
# - Microservices architecture
# - Unit testing (pytest)

# Minimum 5 years of professional development experience.
# Strong communication and problem-solving skills required.
# """

# SAMPLE_RESUME_1 = """
# JOHN DOE
# Email: john@example.com | Phone: +1-234-567-8900

# PROFESSIONAL SUMMARY
# Senior Python Developer with 6+ years of experience building scalable backend systems.
# Expert in Django, FastAPI, and cloud technologies. Strong problem solver with excellent
# communication skills.

# TECHNICAL SKILLS
# - Languages: Python (Expert), JavaScript (Intermediate)
# - Frameworks: Django (6 years), FastAPI (3 years)
# - Databases: PostgreSQL (6 years), MongoDB (2 years)
# - Cloud: AWS (EC2, S3, Lambda, RDS) - 5 years
# - DevOps: Docker (5 years), Kubernetes (2 years)
# - Tools: Git, Jenkins, GitHub Actions, PostgreSQL
# - Testing: pytest, unittest

# WORK EXPERIENCE

# Senior Backend Developer | TechCorp Inc. (2019 - Present)
# - Designed and implemented microservices architecture
# - Built REST APIs using FastAPI handling 1M+ requests/day
# - Managed PostgreSQL databases with 100GB+ data
# - Deployed applications on AWS using Docker & Kubernetes
# - Led team of 3 junior developers

# Python Developer | StartupXYZ (2017 - 2019)
# - Developed Django applications for e-commerce platform
# - Implemented Redis caching solutions
# - Created comprehensive pytest test suite (90%+ coverage)

# EDUCATION
# B.S. in Computer Science - University Name (2016)

# CERTIFICATIONS
# - AWS Solutions Architect (2021)
# - Docker Certified Associate (2020)
# """

# SAMPLE_RESUME_2 = """
# JANE SMITH
# Email: jane@example.com

# SUMMARY
# Python developer with 3 years of experience in web development and data analysis.

# SKILLS
# - Python
# - JavaScript/React
# - HTML/CSS
# - MySQL
# - Basic AWS knowledge
# - Git

# EXPERIENCE
# Mid-Level Developer | WebAgency (2021 - Present)
# - Built front-end applications with React
# - Created small Python scripts for data processing
# - Basic REST API development

# Junior Developer | Learning Company (2020 - 2021)
# - Web development internship
# - Python basics

# EDUCATION
# Bootcamp Certificate in Web Development (2020)
# """

# SAMPLE_RESUMES = [
#     {"name": "John Doe", "resume_text": SAMPLE_RESUME_1},
#     {"name": "Jane Smith", "resume_text": SAMPLE_RESUME_2}
# ]


# def print_section(title: str):
#     """Print formatted section title"""
#     print(f"\n{'='*60}")
#     print(f"  {title}")
#     print(f"{'='*60}\n")


# def test_health():
#     """Test health check endpoint"""
#     print_section("1. HEALTH CHECK")
#     try:
#         response = requests.get(f"{BASE_URL}/health")
#         print(f"Status: {response.status_code}")
#         print(json.dumps(response.json(), indent=2))
#         return response.status_code == 200
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return False


# def test_info():
#     """Test info endpoint"""
#     print_section("2. API INFORMATION")
#     try:
#         response = requests.get(f"{BASE_URL}/info")
#         print(f"Status: {response.status_code}")
#         data = response.json()
#         print(f"App: {data.get('app_name')} v{data.get('version')}")
#         print(f"Current Stage: {data.get('current_stage')}")
#         print(f"Features: {len(data.get('features', []))} available")
#         return response.status_code == 200
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return False


# def test_analyze_jd():
#     """Test JD analysis"""
#     print_section("3. ANALYZE JOB DESCRIPTION")
#     try:
#         response = requests.post(
#             f"{BASE_URL}/analyze-jd",
#             json={
#                 "jd_text": SAMPLE_JD,
#                 "company_name": "TechCorp",
#                 "job_title": "Senior Python Developer"
#             }
#         )
#         print(f"Status: {response.status_code}")
#         data = response.json()
#         print(f"✓ Job Level: {data.get('job_level')}")
#         print(f"✓ Key Requirements: {', '.join(data.get('key_requirements', [])[:5])}")
#         print(f"✓ Processing Status: {data.get('processing_status')}")
#         return response.status_code == 200
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return False


# def test_match_resume():
#     """Test single resume matching"""
#     print_section("4. SINGLE RESUME MATCHING")
#     try:
#         response = requests.post(
#             f"{BASE_URL}/match-resume",
#             json={
#                 "resume_text": SAMPLE_RESUME_1,
#                 "job_description_text": SAMPLE_JD
#             }
#         )
#         print(f"Status: {response.status_code}")
#         data = response.json()
#         print(f"✓ Overall Match Score: {data.get('overall_match_score')}%")
#         print(f"✓ Fuzzy Match Score: {data.get('fuzzy_match_score')}%")
#         print(f"✓ Semantic Match Score: {data.get('semantic_match_score')}%")
#         print(f"✓ Matched Skills: {len(data.get('matched_skills', []))}")
#         print(f"✓ Missing Skills: {len(data.get('missing_skills', []))}")
#         print(f"✓ Summary: {data.get('summary')}")
#         return response.status_code == 200
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return False


# def test_analyze_and_match():
#     """Test combined JD analysis and resume matching"""
#     print_section("5. ANALYZE & MATCH (COMBINED)")
#     try:
#         response = requests.post(
#             f"{BASE_URL}/analyze-and-match",
#             json={
#                 "jd_text": SAMPLE_JD,
#                 "resume_text": SAMPLE_RESUME_1,
#                 "company_name": "TechCorp",
#                 "job_title": "Senior Python Developer"
#             }
#         )
#         print(f"Status: {response.status_code}")
#         data = response.json()
#         print(f"✓ Combined Score: {data.get('combined_score')}%")
#         print(f"✓ Recommendation: {data.get('recommendation')}")
#         print(f"✓ JD Level: {data.get('jd_analysis', {}).get('job_level')}")
#         print(f"✓ Resume Match: {data.get('resume_match', {}).get('overall_match_score')}%")
#         return response.status_code == 200
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return False


# def test_batch_match():
#     """Test batch resume matching"""
#     print_section("6. BATCH RESUME MATCHING")
#     try:
#         response = requests.post(
#             f"{BASE_URL}/batch-match-resumes",
#             json={
#                 "job_description_text": SAMPLE_JD,
#                 "resumes": SAMPLE_RESUMES
#             }
#         )
#         print(f"Status: {response.status_code}")
#         data = response.json()
#         print(f"✓ Total Resumes Processed: {data.get('total_resumes')}")
#         print(f"✓ Average Match Score: {data.get('average_match_score')}%")
        
#         print("\n📊 Rankings:")
#         for i, result in enumerate(data.get('results', []), 1):
#             print(f"  {i}. {result.get('name')} - {result.get('match_score')}%")
        
#         top = data.get('top_candidate', {})
#         print(f"\n🏆 Top Candidate: {top.get('name')} ({top.get('match_score')}%)")
#         print(f"   Summary: {top.get('summary')}")
        
#         return response.status_code == 200
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return False


# def main():
#     """Run all tests"""
#     print("\n" + "="*60)
#     print("  COLD EMAIL AGENT - API TEST SUITE")
#     print("="*60)
#     print(f"Testing API at: {BASE_URL}")
    
#     results = {
#         "Health Check": test_health(),
#         "API Info": test_info(),
#         "Analyze JD": test_analyze_jd(),
#         "Match Resume": test_match_resume(),
#         "Analyze & Match": test_analyze_and_match(),
#         "Batch Matching": test_batch_match(),
#     }
    
#     # Summary
#     print_section("TEST SUMMARY")
#     passed = sum(1 for v in results.values() if v)
#     total = len(results)
    
#     for test_name, passed_test in results.items():
#         status = "✓ PASSED" if passed_test else "✗ FAILED"
#         print(f"{status}: {test_name}")
    
#     print(f"\n📊 Results: {passed}/{total} tests passed")
    
#     if passed == total:
#         print("\n🎉 All tests passed! API is ready to use.")
#     else:
#         print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")
    
#     return passed == total


# if __name__ == "__main__":
#     import sys
    
#     # Check if server is running
#     try:
#         requests.get(f"{BASE_URL}/health", timeout=2)
#     except Exception:
#         print("\n❌ ERROR: Cannot connect to API server!")
#         print(f"   Make sure the server is running at {BASE_URL}")
#         print("\n   Start the server with:")
#         print("   $ python main.py")
#         sys.exit(1)
    
#     # Run tests
#     success = main()
#     sys.exit(0 if success else 1)
