"""An interpretable nearest-neighbour experiment using synthetic incident windows."""
from math import dist, isfinite
from statistics import mean

# Each example is one simulated observation. Features are in native units.
features = ["Latency (ms)", "CPU (%)", "Memory (%)", "Errors (%)", "Pool use (%)", "Recent rollout"]
scale = (1500, 100, 100, 100, 100, 1)
examples = {
    "Database connection pool exhaustion": [(1170,35,48,4,98,0),(920,41,55,7,95,0),(1520,36,50,12,100,0)],
    "API latency spike": [(1300,35,48,3,33,0),(1060,29,43,2,22,0),(1420,38,52,8,41,0)],
    "Memory leak": [(210,35,97,2,21,0),(110,42,94,1,38,0),(460,39,99,3,36,0)],
    "CPU utilization spike": [(250,98,47,3,32,0),(480,99,50,1,38,0),(90,94,55,1,24,0)],
    "Service outage": [(1800,8,47,99,10,0),(2250,22,51,100,24,0),(1200,13,40,97,11,0)],
    "Deployment failure": [(180,31,51,21,28,1),(510,48,64,35,35,1),(110,36,52,8,26,1)],
    "Healthy baseline": [(90,32,48,0,26,0),(62,29,41,0,20,0),(110,38,54,1,36,0)]
}

def rank(observation, training=examples):
    if len(observation)!=6 or any(not isfinite(x) or x<0 for x in observation) or any(x>100 for x in observation[1:5]) or observation[5] not in (0,1):
        raise ValueError("Supply latency, four percentages and a binary rollout flag.")
    def normalize(row):
        return [x/s for x,s in zip(row,scale)]
    target = normalize(observation)
    return sorted((mean(sorted(dist(target, normalize(r)) for r in records)[:2]),label)
                  for label,records in training.items())

def explain(observation):
    scores = rank(observation)
    best,label = scores[0]
    gap = scores[1][0]-best
    verdict = "Collect more evidence" if best>.53 or gap<.10 else label
    print("Assessment  |",verdict)
    for score, name in scores[:3]:
        print(f"{score:5.3f}       | {name}")
    # Replace one feature at a time with the runner-up's average.
    alternatives = examples[scores[1][1]]
    shifts = []
    for j, feature in enumerate(features):
        value = mean(r[j] for r in alternatives)
        if j==5: value = round(value)
        trial = list(observation)
        trial[j] = value
        new = rank(trial)
        delta = dict((name,d) for d,name in new)
        shifts.append((gap-(delta[scores[1][1]]-delta[label]),feature,value,new[0][1]))
    _,feature,value,winner = max(shifts)
    print(f"Most sensitive input  | {feature}")
    print(f"Changing only that input to {value:.1f} makes {winner} the nearest class.")
    return verdict
