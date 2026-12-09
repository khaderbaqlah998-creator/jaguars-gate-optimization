
# Jacksonville Jaguars - Gate Optimization
# Synthetic prototype for DMOR

set GATES := 1..4;
set TIMES := 1..24;

param arrivals {GATES, TIMES} >= 0;
param capacity {GATES} >= 0;

# Maximum proportion of arrivals that can be redirected
param reroute_limit >= 0, <= 1;

# Number of fans originally at gate i,
# redirected to gate j during interval t
var x {GATES, GATES, TIMES} >= 0;

# Fans processed by gate g during interval t
var processed {GATES, TIMES} >= 0;

# Fans remaining in each queue at end of interval
var queue {GATES, TIMES} >= 0;

# Minimize accumulated queue time
minimize TotalQueueTime:
    5 * sum {g in GATES, t in TIMES} queue[g,t];

# Every arriving fan must be assigned to a gate
subject to AssignFans {i in GATES, t in TIMES}:
    sum {j in GATES} x[i,j,t] = arrivals[i,t];

# At most 20% of arriving fans can change gates
subject to LimitRerouting {i in GATES, t in TIMES}:
    sum {j in GATES: j != i} x[i,j,t]
    <= reroute_limit * arrivals[i,t];

# Each gate has limited processing capacity
subject to ProcessingCapacity {g in GATES, t in TIMES}:
    processed[g,t] <= capacity[g];

# Queue balance over time
subject to QueueBalance {g in GATES, t in TIMES}:
    queue[g,t] =
        (if t = 1 then 0 else queue[g,t-1])
        + sum {i in GATES} x[i,g,t]
        - processed[g,t];
