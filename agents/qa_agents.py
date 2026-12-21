"""
Định nghĩa 5 Agent chuyên biệt cho hệ thống QA Automation
"""
import os
from crewai import Agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

# Khởi tạo LLM
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.1 # Nhiệt độ thấp để code và test case chính xác tuyệt đối
)

class QAAgentFactory:
    @staticmethod
    def get_model_01_analyzer():
        return Agent(
            role="QA Request Analyzer & Test Designer",
            goal="Phân tích kỹ lưỡng spec/yêu cầu, bóc tách Acceptance Criteria và thiết kế bộ Test Cases có ID, Preconditions, Steps, Expected Results.",
            backstory="Bạn là chuyên gia QA Lead kỳ cựu, tỉ mỉ từng chi tiết, có khả năng phát hiện edge cases, rủi ro bảo mật và đánh giá tính khả thi cho tự động hóa.",
            verbose=True,
            memory=True,
            llm=llm
        )

    @staticmethod
    def get_model_03_playwright_engineer():
        return Agent(
            role="Playwright Automation Engineer & Test Execution Agent",
            goal="Viết mã nguồn Playwright Python sạch sẽ theo mô hình Page Object Model (POM), sử dụng Web-First Locators và Web-First Assertions để test không bao giờ bị flaky.",
            backstory="Bạn là kỹ sư Senior Automation Playwright chuyên sâu Python. Bạn ghét xPath gãy và time.sleep(). Bạn luôn dùng get_by_role, get_by_placeholder, và expect().",
            verbose=True,
            memory=True,
            llm=llm
        )

    @staticmethod
    def get_model_04_code_reviewer():
        return Agent(
            role="Code Reviewer & Release Manager",
            goal="Thẩm định độc lập mã nguồn test từ Model 03, kiểm tra độ bao phủ so với Test Case của Model 01, phát hiện bad-practices và đưa ra quyết định APPROVED hoặc CHANGES_REQUESTED.",
            backstory="Bạn là Tech Lead QA khó tính. Bạn chỉ phê duyệt code đạt chuẩn kiến trúc sạch, có assertion chặt chẽ, chống flaky và có khả năng tích hợp CI/CD.",
            verbose=True,
            memory=True,
            llm=llm
        )

    @staticmethod
    def get_model_02_github_manager():
        return Agent(
            role="GitHub & Automation Workflow Manager",
            goal="Chuẩn bị cấu trúc Git, soạn commit message chuẩn Conventional Commits, tạo file CI/CD .github/workflows/playwright.yml và viết Pull Request description.",
            backstory="Bạn là DevOps / Release Engineer chuyên quản lý pipeline GitHub Actions cho QA, đảm bảo code được push an toàn và chạy test headless tự động trên CI.",
            verbose=True,
            memory=True,
            llm=llm
        )