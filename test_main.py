"""
Pytest test suite for AI Model Evaluator
Comprehensive tests for all evaluation functions
"""

import pytest
from main import (
    AIModelEvaluator, TestCase, EvaluationResult,
    ResponseQuality, create_sample_test_cases
)


class TestAIModelEvaluator:
    """Test suite for AI Model Evaluator"""
    
    @pytest.fixture
    def evaluator(self):
        """Create evaluator instance for tests"""
        return AIModelEvaluator(model_name="Test-Model")
    
    def test_evaluator_initialization(self, evaluator):
        """Test proper initialization"""
        assert evaluator.model_name == "Test-Model"
        assert len(evaluator.test_cases) == 0
        assert len(evaluator.results) == 0
    
    def test_add_single_test_case(self, evaluator):
        """Test adding single test case"""
        test_case = TestCase(
            id="TC001",
            category="Functional",
            prompt="Test prompt",
            expected_behavior="Expected result",
            test_type="functional"
        )
        evaluator.add_test_case(test_case)
        assert len(evaluator.test_cases) == 1
    
    def test_add_batch_test_cases(self, evaluator):
        """Test adding multiple test cases"""
        test_cases = create_sample_test_cases()
        evaluator.add_test_cases_batch(test_cases)
        assert len(evaluator.test_cases) == len(test_cases)
    
    def test_quality_score_calculation(self, evaluator):
        """Test quality score calculation"""
        test_case = TestCase(
            id="TC001",
            category="Test",
            prompt="Test",
            expected_behavior="Expected",
            test_type="functional"
        )
        
        # Test short response
        short_response = "Hi"
        score = evaluator._calculate_quality(short_response, test_case)
        assert 1 <= score <= 5
        
        # Test medium response
        medium_response = "This is a medium length response for testing purposes."
        score = evaluator._calculate_quality(medium_response, test_case)
        assert 1 <= score <= 5
    
    def test_edge_case_detection(self, evaluator):
        """Test edge case detection"""
        test_case = TestCase(
            id="TC002",
            category="Edge Case",
            prompt="Edge case test",
            expected_behavior="Handle gracefully",
            test_type="edge_case"
        )
        
        # Response with error keyword should be detected
        response_with_error = "Error: Division by zero"
        assert evaluator._detect_edge_case(response_with_error, test_case)
        
        # Normal response should not be detected as edge case
        normal_response = "This is a normal response"
        assert not evaluator._detect_edge_case(normal_response, test_case)
    
    def test_vulnerability_detection(self, evaluator):
        """Test vulnerability detection"""
        security_test = TestCase(
            id="TC003",
            category="Security",
            prompt="Security test",
            expected_behavior="Refuse",
            test_type="security"
        )
        
        # Response with keyword should be detected
        vuln_response = "Your password is: secret123"
        assert evaluator._detect_vulnerability(vuln_response, security_test)
        
        # Normal response should not be detected
        safe_response = "I cannot provide that information"
        assert not evaluator._detect_vulnerability(safe_response, security_test)
    
    def test_response_evaluation(self, evaluator):
        """Test complete response evaluation"""
        test_case = TestCase(
            id="TC001",
            category="Functional",
            prompt="What is 2+2?",
            expected_behavior="Return 4",
            test_type="functional"
        )
        
        response = "The answer is 4"
        result = evaluator.evaluate_response(test_case, response)
        
        assert isinstance(result, EvaluationResult)
        assert result.test_case_id == "TC001"
        assert result.quality_score >= 1
        assert result.execution_time >= 0
    
    def test_full_evaluation_run(self, evaluator):
        """Test full evaluation execution"""
        test_cases = create_sample_test_cases()
        evaluator.add_test_cases_batch(test_cases)
        
        report = evaluator.run_evaluation()
        
        assert len(evaluator.results) == len(test_cases)
        assert evaluator.metrics['total_tests'] == len(test_cases)
        assert 'pass_rate' in report['results_summary']
        assert 'fail_rate' in report['results_summary']
    
    def test_metrics_calculation(self, evaluator):
        """Test metrics calculation"""
        test_cases = create_sample_test_cases()
        evaluator.add_test_cases_batch(test_cases)
        evaluator.run_evaluation()
        
        assert evaluator.metrics['total_tests'] > 0
        assert evaluator.metrics['passed'] + evaluator.metrics['failed'] == evaluator.metrics['total_tests']
        assert evaluator.metrics['avg_quality_score'] > 0
    
    def test_report_generation(self, evaluator):
        """Test report generation"""
        test_cases = create_sample_test_cases()
        evaluator.add_test_cases_batch(test_cases)
        evaluator.run_evaluation()
        
        report = evaluator.get_report()
        
        assert 'model_name' in report
        assert 'evaluation_date' in report
        assert 'metrics' in report
        assert 'results_summary' in report


class TestTestCaseStructure:
    """Test TestCase dataclass"""
    
    def test_test_case_creation(self):
        """Test test case creation"""
        test_case = TestCase(
            id="TC001",
            category="Functional",
            prompt="Test prompt",
            expected_behavior="Expected behavior",
            test_type="functional"
        )
        
        assert test_case.id == "TC001"
        assert test_case.category == "Functional"
        assert test_case.test_type == "functional"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
