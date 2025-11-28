from observability.logger import log
import uuid

def synthesize(topic, compacted_facts, k_bullets=5):
    top = sorted(compacted_facts, key=lambda f: f["credibility"], reverse=True)[:k_bullets]
    exec_summary = f"{topic}: Key points — " + " ".join([t['fact'][:140]+'.' for t in top[:3]])
    bullets = [t['fact'] for t in top]
    deep = "\n\n".join([f"- {t['fact']} (cred: {t['credibility']}, support: {t['support_count']})" for t in top])
    report = {
        "report_id": str(uuid.uuid4()),
        "topic": topic,
        "executive_summary": exec_summary,
        "top_bullets": bullets,
        "deep_dive": deep,
        "facts": top
    }
    log({"event":"synthesizer_generated","report_id":report["report_id"]})
    return report
