# A fair random assignment without an envy-free draw

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07608](https://hexagonmath.org/2612.07608).

There are n people and n things, for example guests and hotel rooms. Everybody has an own order of preference and gets
exactly one thing, by a lottery. The lottery is fair in this sense: for every person and every number k, nobody else has a
better chance to get one of the k things that this person likes best. So nobody wants to exchange their chances with
anybody else.

After the draw there can still be envy. How often depends on more than the chances, it depends on how the draw is organized.
Kawase, Suksompong, Sumita and Yokoi [1] asked whether one can always organize it such that nobody envies any given other
person in more than half of all cases, without changing anybody's chances. Li, He and Li [2] proved this for up to four
people and conjectured it for every number of people.

The note in this repository, [paper.tex](paper.tex), shows that the conjecture is false. There is an example with 19 people.

## A small example

Three people all like a better than b, and b better than c. Everybody gets each thing with chance 1/3.

- One way to draw: take one of the three rounds (a, b, c), (b, c, a), (c, a, b). In a round, the first letter is for the first
  person, the second letter for the second person, and the third letter for the third person. In two of the three rounds the
  first person envies the third one. That is more than half of all cases.
- A better way: take one of all six orders of the letters a, b, c. Then everybody envies everybody else in three of six cases.

So here the draw can be organized well. The question was whether this is always so.

## The results

1. There is an example with 19 people. All chances are multiples of 1/10. However one organizes the draw, somebody envies
   somebody else with a chance of at least 68/135 = 0.5037...
2. With many people it gets worse. For every number below 5/8 = 0.625 there are examples in which some chance of envy is
   larger than this number, however one organizes the draw.
3. It cannot get arbitrarily bad. For every number of people and all preferences one can organize the draw such that nobody
   envies any given other person with a chance of more than 1/2 + 1/(2 pi) = 0.6591... Before, no bound below 1 was known that
   holds for all numbers of people.

The best bound for all numbers of people is not known, it lies between 0.625 and 0.6592. The smallest example has between
5 and 19 people.

## The idea of the example

Five of the 19 people, called A, B, C, D and E, are the main ones. The others link them. For example, four of the others take
four things out of a set of five, and only A or B can get the fifth one. In this way the main people get their "high" things
all together, with chance 2/5, or their "low" things all together, with chance 3/5. In the first case four of the five envy
other main people for sure. To make up for this, there has to be little envy in the second case. This gives 13 conditions on the
draw. Each one says that two things go to two given people together with a chance of at least 1/10. These conditions
contradict each other: they would give the thing b1 to B with a chance of at least 3/10, but this chance is only 1/5.

## Check it

    python3 verify.py
    python3 second_check.py

They need Python 3.8 or later and no other packages, and each one takes a second or two. The last line has to be CONFIRMED.
The first program reads the example from [example.json](example.json) and checks with whole numbers that the lottery is fair and
that the 13 chances of envy cannot all be small. The second program shares no code with the first one. It makes the example
from the description in the note and finds the smallest possible largest chance of envy among the five main people: 68/135. Both also
test the results for many people on small or random examples. They run on GitHub after every change. The proofs in the note
do not depend on them.

## Where the question comes from

Random assignment is studied in economics, for example for school seats, public housing and jobs. A table of chances is fair
in the sense above if it is envy-free with respect to stochastic dominance (Bogomolnaia and Moulin, 2001). A way to organize the
draw for a given table is called a decomposition of the table.

How the work was made is stated in the Acknowledgments of the note.

## References

1. Y. Kawase, W. Suksompong, H. Sumita and Y. Yokoi, [Decomposition envy-freeness in random
   assignment](https://arxiv.org/abs/2604.16973), Mathematical Social Sciences 141 (2026), 102532.
2. K. Li, Y. He and Q. Li, [Envy-free decompositions of random assignments: settling four agents, and what lies
   beyond](https://arxiv.org/abs/2609.35192v1), preprint, September 2026. Conjecture 4.5.

## License and citation

Programs: MIT License. Note, text and data: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this
work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
