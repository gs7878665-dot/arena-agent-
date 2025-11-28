import json
import uuid
from observability.logger import log

def plan(topic, constraints=None):
    # deterministic simple planner: splits into 4 subtopics (customize later with LLM)
    subtopics = [
        {"id":"s1","title":f"Overview of {topic}","queries":[f"{topic} overview", f"what is {topic}"], "expected_type":"article","priority":1},
        {"id":"s2","title":"Technical approaches","queries":[f"{topic} methods", f"{topic} technologies"], "expected_type":"article","priority":2},
        {"id":"s3","title":"Data & measurements","queries":[f"{topic} data", f"{topic} statistics"], "expected_type":"data","priority":3},
        {"id":"s4","title":"Economics & policy","queries":[f"{topic} policy", f"{topic} cost analysis"], "expected_type":"article","priority":4},
    ]
    plan = {"plan_id": str(uuid.uuid4()), "topic": topic, "subtopics": subtopics}
    log({"event":"planner_plan","plan":plan})
    return plan
