# Probe: {{NAME}}

<!--
  Write sections 1 to 5 BEFORE the run, and do not edit them afterwards. They are the
  record of what was asked and what would have counted as an answer, and their whole value
  is that they were fixed before any number existed. Section 6 is the only part written
  after the run, because its values cannot exist before it.

  If you find yourself writing section 6 first, you are describing a run rather than
  designing one. That is allowed, but it is not this status: set spec_status to
  "reconstructed-after-run" in config.json and say in spec_note what the run cannot claim.
-->

Written {{DATE}}, before the run. Status: pre-registered.

## 1. Question

One sentence, in the form a reader could answer yes or no to. Name the quantity and the
comparison, not the topic.

## 2. Eligible population

Who is in, who is out, and the rule that decides it. Give the counts you expect and where
the population comes from. If the population is chosen by a seed, name the seed here and in
config.json. If a subset is selected after the fit, that is not this section: it belongs in
section 4 as a stated restriction, and it has to be visible.

## 3. Statistic

The exact estimator: units, aggregation level, denominator, interval method, draws and seed.
Enough that a second person computes the same number from the same scores.

## 4. Decision rule

The threshold fixed in advance: what the statistic has to exceed, in which direction, at
which level, for the question to be answered yes. Say what happens to a near miss.

## 5. What would falsify it

The observation that would make the answer no, stated concretely enough that you would
recognise it. "A smaller number" is not a falsifier. "The effect on the matched subset is
inside the interval of the unrelated control" is.

## 6. Declared values

Filled after the run. `verify.py` reads this table and fails on any value the outputs do not
reproduce. A number is compared at the precision it is written with, so 0.200 passes on
0.2004 and fails on 0.201.

| value | declared | file |
| --- | --- | --- |

## Notes

What the run can claim, and what it cannot. If a decision was made after seeing the
numbers, it goes here with that stated.
