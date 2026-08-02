import os
from datetime import datetime
from src.agents.analyst import AnalystAgent
from src.agents.coder import CoderAgent
from src.agents.reviewer import ReviewerAgent
from src.utils import save_output

MAX_ITERATIONS = 3

class Pipeline:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY required")
        self.analyst  = AnalystAgent(api_key=self.api_key)
        self.coder    = CoderAgent(api_key=self.api_key)
        self.reviewer = ReviewerAgent(api_key=self.api_key)

    def run(self, idea, instrument, add_logger=False):
        result = {"success":False,"decision":None,"strategy_code":None,"logger_code":None,"strategy_file":None,"logger_file":None,"iterations":0,"analyst_response":None,"reviewer_response":None}
        print(f"\n{'#'*50}\n# PIPELINE START | {instrument}\n{'#'*50}")

        analyst_result = self.analyst.evaluate(idea, instrument)
        result["analyst_response"] = analyst_result["response"]
        result["decision"] = analyst_result["decision"]

        if analyst_result["decision"] == "REJECTED":
            print("✗ REJECTED by analyst")
            return result

        specification = analyst_result["specification"]
        strategy_code = None
        previous_code = None
        errors = None

        for i in range(1, MAX_ITERATIONS + 1):
            result["iterations"] = i
            print(f"\n── Iteration {i}/{MAX_ITERATIONS} ──")
            coder_result = self.coder.generate(specification, instrument, previous_code, errors)
            strategy_code = coder_result["code"]
            review_result = self.reviewer.review(strategy_code, specification, instrument)
            result["reviewer_response"] = review_result["response"]
            if review_result["decision"] == "PASSED":
                print(f"✓ Approved after {i} iteration(s)")
                break
            errors = review_result["errors"]
            previous_code = strategy_code

        result["strategy_code"] = strategy_code
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = save_output(f"strategy_{instrument}_{ts}.txt", strategy_code)
        result["strategy_file"] = path
        result["success"] = True
        print(f"✓ Saved: {path}")

        if add_logger:
            logger_result = self.coder.add_logger(strategy_code, instrument)
            logger_code = logger_result["code"]
            lr = self.reviewer.review_logger(logger_code, strategy_code)
            if lr["decision"] == "ERRORS":
                logger_result = self.coder.add_logger(strategy_code, instrument)
                logger_code = logger_result["code"]
            result["logger_code"] = logger_code
            lpath = save_output(f"strategy_{instrument}_{ts}_logger.txt", logger_code)
            result["logger_file"] = lpath
            print(f"✓ Logger saved: {lpath}")

        print(f"\n{'#'*50}\n# DONE | Decision: {result['decision']} | Iterations: {result['iterations']}\n{'#'*50}")
        return result
