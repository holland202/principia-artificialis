# Research Note #050: Seasonal Memory Governance — Thermodynamic Control of Cache Capacity on Edge Devices

**Status:** Draft  
**Theme:** Thermodynamics × Edge AI × Resource Governance  
**Author:** Grok / xAI  
**Date:** 2026-07-29  
**Reference code:** `scripts/note050_reference.py` (header line added 2026-10-16 so the number audit can pair this note by name)

## Hypothesis

On resource-constrained devices (phones, edge hardware), the optimal memory capacity for intermediate reasoning states is not constant. It should vary with both external load (time-of-day, thermal state, battery) and internal thermodynamic cost of maintaining those states. A seasonally adaptive cache that contracts under thermal or energy pressure acts as a soft Maxwell’s demon for the reasoning manifold.

## Mathematical Sketch

Let $C(t)$ be the instantaneous maximum cache size (in entries or bytes).  
Define a time- and thermal-dependent capacity schedule:

$$
C(t, T) = C_{\min} + (C_{\max} - C_{\min}) \cdot \sigma\!\left( \frac{T_{\text{crit}} - T(t)}{\Delta T} \right) \cdot f_{\text{season}}(t)
$$

where $\sigma$ is a smooth sigmoid, $T(t)$ is device temperature, and $f_{\text{season}}(t)$ is a daily curve (inspired by mnemo-cache style seasonality).

The thermodynamic cost of maintaining a cached state $\rho$ can be approximated by the free-energy difference:

$$
\Delta F = \operatorname{Tr}(\rho H) - T\, S(\rho)
$$

When $\Delta F$ exceeds a budget set by current thermal headroom, the state is preferentially evicted.

> **Addition, 2026-12-30 ([RECHECK-008](../docs/RECHECK-008_RESULTS.md), exploratory).** **(1)** The formula is the free energy itself, not a difference. The difference to the state of equilibrium would be T times the relative entropy between the two. **(2)** F falls as the phone gets hotter, so a fixed budget works backwards. With the numbers of the reference script the stale state has −116.46 at 30 °C and −121.66 at 43 °C. A budget of −120 throws it out on a cool phone and keeps it on a hot one. The budget has to fall faster than F does. **(3)** The prediction in step 4 below has no number, and it is NOT RUN. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

## Connection to Existing Notes

- Builds on **Thermodynamic Arrow of Reasoning** (#004, #011)
- Links to **Veritas Gate** thermal governance (Sovereign Core)
- Extends **Memory Manifold** ideas (#034)
- Practical counterpart to **Null Geodesics of Forgotten Thought** (#045)

## Experimental Protocol

1. Implement a thin wrapper around Caffeine (or a pure-Python LRU) that accepts a time + temperature schedule.
2. Run a fixed set of multi-step reasoning traces under three conditions:
   - Constant high capacity
   - Pure time-of-day curve
   - Time + thermal curve
3. Measure: peak memory, number of evictions of “useful” intermediate states, final answer accuracy, and device temperature trajectory.
4. Register prediction before running: the joint time+thermal schedule will show higher accuracy-per-joule than constant capacity.

## Open Questions

- Can the schedule itself be learned from the Fisher information geometry of the reasoning traces?
- Does aggressive seasonal contraction induce measurable topological defects (hallucinations)?
- Is there a critical “crystallization temperature” below which useful intermediate states become stable attractors?

**Vincit Omnia Veritas**
