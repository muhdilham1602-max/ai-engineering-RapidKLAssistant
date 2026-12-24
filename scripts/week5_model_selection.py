"""Rapid KL intent experiment v1.0. Run from any directory with Python 3.12."""
import csv, json, math, platform, re, statistics, time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "evaluation"
# Original synthetic training split. Each class has four English and four Malay examples.
TRAIN = {
    "routes": ["Which buses stop at Central", "List routes serving the market",
               "What bus goes to the hospital", "Which routes serve station A",
               "Bas apa melalui taman", "Laluan mana berhenti di pasar",
               "Senarai bas di stesen", "Bas yang berhenti dekat sekolah"],
    "sequence": ["List stops for trip X", "Show the stop sequence",
                 "Give all stops in order", "Ordered stops along this trip",
                 "Turutan hentian bas", "Senaraikan hentian perjalanan ini",
                 "Susun perhentian mengikut urutan", "Urutan stesen bagi laluan ini"],
    "clarify": ["I forgot the stop name", "Not sure which stop",
                "Two stops have the same name", "I need help identifying this station",
                "Saya tak tahu nama hentian", "Tak pasti lokasi sebenar",
                "Nama sama yang mana satu", "Boleh bantu pilih antara dua hentian"],
    "live": ["Is the bus late now", "When will my next bus arrive",
             "Live arrival in minutes", "Any service delays right now",
             "Bas dah sampai ke", "Ada gangguan sekarang",
             "Berapa minit lagi bas tiba", "Bas lambat hari ini"],
    "outside": ["What is the ticket price", "What fare do I pay",
                "How much does a pass cost", "Plan a transfer to rail",
                "Berapakah tambang bas", "Harga tiket bulanan",
                "Cara tukar ke MRT", "Nak sambung ke tren"]
}
MODELS = ["RKL-MNB", "RKL-BNB", "RKL-1NN"]
SMOKE = "Please list routes at campus"

def words(s):
    return Counter(re.findall(r"\w+", s.casefold()))

def fit(model):
    rows = [(y, words(q)) for y in TRAIN for q in TRAIN[y]]
    vocab = sorted(set().union(*(set(v) for _, v in rows)))
    if model == "RKL-1NN":
        def predict(s):
            x = words(s)
            # The query norm is constant across all neighbours.
            return max(rows, key=lambda row: sum(x[t]*n for t,n in row[1].items())
                       / math.sqrt(sum(n*n for n in row[1].values())))[0]
        return predict
    weights = {}
    for y in TRAIN:
        docs = [v for label,v in rows if label == y]
        counts = sum(docs, Counter())
        if model == "RKL-MNB":
            weights[y] = {t:math.log((counts[t]+1)/(counts.total()+len(vocab))) for t in vocab}
        else:
            weights[y] = {t:(1+sum(t in v for v in docs))/(len(docs)+2) for t in vocab}
    def predict(s):
        x = words(s)
        def score(y):
            w = weights[y]
            if model == "RKL-MNB":
                return sum(n*w[t] for t,n in x.items() if t in w)
            return sum(math.log(p if t in x else 1-p) for t,p in w.items())
        return max(TRAIN, key=score)  # equal priors, first class wins ties
    return predict

def run():
    tests = json.loads((ROOT/"week5_private_eval.json").read_text(encoding="utf8"))
    train = [words(q) for group in TRAIN.values() for q in group]
    assert len(tests)==len({t["id"] for t in tests})==len({t["question"] for t in tests})==10
    assert Counter(t["category"] for t in tests)==Counter({y:2 for y in TRAIN})
    for t in tests:
        assert all(t[k] for k in "requirement_id item_type difficulty_or_risk input_reference question evidence ground_truth ground_truth_source scoring_note metric".split())
        assert t["category"]==t["ground_truth"] and words(t["question"]) not in train+[words(SMOKE)]
    results = []
    for model in MODELS:
        start = time.perf_counter_ns()
        predict = fit(model)
        fit_ms = round((time.perf_counter_ns()-start)/1e6,6)
        smoke = predict(SMOKE)
        assert smoke in TRAIN
        rows = []
        for t in tests:
            q = t["question"]
            start = time.perf_counter_ns()
            try:
                out = predict(q)
                elapsed = time.perf_counter_ns()-start
                status = "OK"
                failure = "" if out==t["ground_truth"] else t["category"]+"->"+out
            except Exception as exc:
                elapsed = time.perf_counter_ns()-start
                out,status,failure = "", "ERROR", type(exc).__name__
            rows.append(dict(model=model,version="1.0",id=t["id"],language=t["language"],
                expected=t["ground_truth"],actual_output=out,status=status,score=int(not failure),
                failure_type=failure,latency_ms=elapsed/1e6,fit_ms_once=fit_ms,smoke=smoke,
                config="casefold unigrams; "+("cosine k=1" if model==MODELS[2] else "alpha=1 uniform priors"),
                api_calls=0,runtime=platform.python_version(),device=platform.machine()))
        ok = [r["latency_ms"] for r in rows if r["status"]=="OK"]
        print(model,fit_ms,smoke,sum(r["score"] for r in rows),statistics.median(ok) if ok else None,
              sum(ok),max(ok,default=None),[(r["id"],r["failure_type"]) for r in rows if not r["score"]])
        results.extend(rows)
    with (ROOT/"week5_evaluation_results.csv").open("w",encoding="utf8",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=results[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)

if __name__=="__main__":
    run()
