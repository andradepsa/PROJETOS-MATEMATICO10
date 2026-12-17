#!/usr/bin/env python3
"""Gera casos 1-60 e verifica cada resposta a partir dos dados impressos.

Caso 54: regras conferidas em Whinihan, The Fibonacci Quarterly 1(4), 1963,
pp. 9-13 (primaria localizada em 2026-12-14); o nome nao entra nos casos.
A regra escondida existe so no codigo interno, nunca nos campos impressos.
"""
import json, math, re, sys
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

def C(n,part,title,intro,data,question,answer,hint,solution,proof,calc=False):
    return {"n":n,"part":part,"title":title,"intro":intro,"data":data,
            "question":question,"answer":answer,"hint":hint,
            "solution":solution,"proof":proof,"calc":calc}

POS = "Positions: T(1) = 1, T(2) = 1."
X = "The hidden number is x = 1.6180339887, rounded here."

CASES = [
C(1,1,"The Locked Contract",
 "A brass card carries five numbers and a promise. Page 6 has already limited the kind of account that may stand behind them. Your first job is to see whether that promise leaves any real choice.",
 ["The page 6 contract applies.","Positions 1 to 5: 1, 1, 2, 3, 5","Each multiplier is an integer from -2 to 3."],
 "How many multiplier pairs fit every printed step, and what term comes next?",
 "1 pair; next term 8",
 "Test pairs against the third term first, then keep only the survivors.",
 "Only one allowed pair fits positions 3, 4 and 5 at the same time. Keep that pair in your register as your rule, without needing its name. It gives 8 at position 6.","enumeration"),
C(2,1,"Two Holes in the Ledger",
 "Rain has lifted two entries from a clerk's ledger. The surviving entries are enough to test the account you locked in Case 1. Nothing else on the page has been changed.",
 ["The page 6 contract applies.","Positions 1 to 10: 1, 1, 2, 3, 5, ?, 13, 21, ?, 55","Each multiplier is an integer from -2 to 3."],
 "What numbers belong in the two holes?",
 "Position 6 = 8; position 9 = 34",
 "Use your rule from Case 1 and check it against every surviving entry.",
 "Your rule fills position 6 with 8 and then reaches the printed 13 and 21. Continuing gives 34 at position 9 and the printed 55, so the whole ledger agrees.","enumeration"),
C(3,1,"Three Claims, One Past",
 "Three archivists claim to know how a damaged table began. Only its later entries survived the fire. The contract on page 6 is the judge.",
 ["Positions 4 to 9: 3, 5, 8, 13, 21, 34","Claim A, positions 1 to 3: 1, 2, 2","Claim B, positions 1 to 3: 1, 1, 2","Claim C, positions 1 to 3: 2, 1, 3","Each multiplier is an integer from -2 to 3."],
 "Which claim can fit the contract and all the surviving entries?",
 "Claim B only",
 "Work backwards from the surviving entries, then compare the three claims.",
 "Working backwards from 3, 5, 8, 13, 21, 34 forces the opening 1, 1, 2. No allowed multiplier pair makes claim A or claim C fit the full table. Claim B is the only survivor.","options"),
C(4,1,"A Window Without a Label",
 "A strip of paper has been cut from the register. Its four numbers are consecutive, but the label is gone. The register itself can tell you where the strip belongs.",
 [POS,"Window: 233, 377, 610, 987","The window lies within positions 1 to 30."],
 "At what position does the window begin?",
 "Position 13",
 "Find 233 in your register and check the three numbers after it.",
 "The register places 233 at position 13. The next entries are 377, 610 and 987, exactly as printed, and no other place in the allowed range matches.","enumeration"),
C(5,1,"Seeds Found Late",
 "A gardener kept a second table using your rule, but with different opening numbers. Only two later entries remain on the card. They are still enough to recover the start.",
 ["The table uses your rule.","Position 5 = 19","Position 8 = 81","The opening numbers are positive integers."],
 "What were the two opening numbers, in order?",
 "2 and 5",
 "Name the openings a and b, then write positions 5 and 8 with them.",
 "Writing the openings as a and b turns the two printed entries into two equations. Solving them gives a = 2 and b = 5. The table then runs 2, 5, 7, 12, 19, 31, 50, 81.","enumeration"),
C(6,1,"The Even Beat",
 "A clockmaker marks each term odd or even and hears a steady beat. The beat is short, so a long table needs no long count. Listen to the first few marks.",
 [POS,"Terms checked = 60","Even term wanted = 17","Marks at positions 1 to 6: odd, odd, even, odd, odd, even"],
 "How many of the checked terms are even, and where is the wanted even term?",
 "20 even terms; the 17th is at position 51",
 "The odd and even marks repeat every three positions.",
 "The marks repeat in blocks of three, with one even term in each block. Sixty positions make 20 blocks. The 17th even term ends block 17, at position 51.","recomputation"),
C(7,1,"Every Fifth Bell",
 "In a tower, a bell rings when a term can be divided exactly by five. The keeper expects clutter and finds order instead. Remainders are easier to track than huge terms.",
 [POS,"Terms checked = 100","Divisor = 5","T(5) = 5, T(10) = 55, T(15) = 610"],
 "How many checked terms ring the bell, and at which positions?",
 "20 terms; positions 5, 10, 15, ..., 100",
 "Track only remainders on division by 5.",
 "The remainders cycle, and remainder 0 occurs exactly at positions divisible by 5. Up to position 100 there are 20 such positions: 5, 10, 15, and so on to 100.","recomputation"),
C(8,1,"The Sister Table",
 "Beside your table stands a sister, built with your rule from a different opening. She is not a copy, yet the two tables keep meeting. One meeting is waiting at position 10.",
 [POS,"Sister opening: 1, 3","The sister uses your rule.","n = 10"],
 "What is the sister term at position n, and how does it compare with T(9) + T(11)?",
 "123; it equals T(9) + T(11)",
 "Build the sister table to position 10, then read your register.",
 "The sister runs 1, 3, 4, 7, 11, 18, 29, 47, 76, 123. Your register gives T(9) = 34 and T(11) = 89, whose total is also 123.","recomputation"),
C(9,1,"Above, Below, Above",
 "A surveyor divides each term by the term before it and watches the results swing. They do not settle from one side only. Three swings are on the table.",
 [POS,X,"Ratio at n means T(n+1) / T(n).","n values: 8, 9, 10"],
 "For each listed n, is the ratio above or below the hidden number?",
 "n = 8 above; n = 9 below; n = 10 above",
 "Compute the three ratios from the register and compare each with x.",
 "The ratios are 34/21, about 1.619048; 55/34, about 1.617647; and 89/55, about 1.618182. Against x they fall above, below and above.","recomputation",True),
C(10,1,"Six Places of Calm",
 "The swinging ratios grow calmer as the table grows. A printer wants the first ratio that already rounds like the hidden number. Six decimal places are the test.",
 [POS,X,"Ratio at n means T(n+1) / T(n).","Decimal places = 6","Success means rounding to 1.618034."],
 "What is the first n whose ratio passes the test?",
 "n = 16",
 "Check ratios in order; do not stop at one that merely looks close.",
 "At n = 15 the ratio rounds to 1.618033, so it still fails. At n = 16, T(17)/T(16) = 1597/987, which rounds to 1.618034. Every earlier ratio fails.","recomputation",True),
C(11,1,"The Fraction Tower",
 "A builder stacks fractions inside fractions, always by the same small move. No term of your table is written on the plans. The finished tower knows them anyway.",
 ["Start = 1","One move replaces the old value v by 1 + 1/v.","Moves = 8"],
 "What exact fraction stands there after all the moves?",
 "55/34",
 "Keep every stage as an exact fraction, never as a decimal.",
 "The stages are 2, 3/2, 5/3, 8/5, 13/8, 21/13, 34/21 and 55/34. After eight moves the exact fraction is 55/34.","recomputation"),
C(12,1,"A Shallow Diagonal",
 "Across the famous triangle of counts, someone has drawn a gentle sloping line. The numbers it crosses look unrelated to your register. Their total says otherwise.",
 [POS,"Diagonal entries: 1, 9, 28, 35, 15, 1","The entries come from one shallow diagonal."],
 "What is their total, and at what position does it stand in the hidden sequence?",
 "89; position 11",
 "Add the diagonal first, then search the register.",
 "The diagonal totals 1 + 9 + 28 + 35 + 15 + 1 = 89. In the register, 89 stands at position 11.","recomputation"),
C(13,1,"The Decimal That Almost Speaks",
 "One eighty-ninth looks as if it were reciting your table digit by digit. Then a carry spoils the recital. Find the exact place where the voice changes.",
 ["1/89 = 0.011235955056179775...","Comparison terms, positions 1 to 6: 1, 1, 2, 3, 5, 8","The comparison starts at decimal place 2."],
 "At what decimal place does the printed decimal first differ, and what digit is printed there?",
 "Decimal place 7; printed digit 9",
 "Line the six terms up under the decimal, starting at place 2.",
 "Places 2 to 6 read 1, 1, 2, 3, 5, as hoped. Place 7 should be 8 for a perfect recital, but the decimal prints 9 because a carry has arrived.","recomputation"),
C(14,1,"Blocks of Three",
 "A larger fraction hides the table in neat blocks of three digits. For a while the blocks behave perfectly. Then a term grows too wide and pushes a carry leftwards.",
 ["1/998999 = 0.000001001002003005008013021034055089144233377610988...","Read blocks of 3 digits after the point.","The first block is 000; the next blocks face positions 1, 2, 3, and so on."],
 "Which position has the first block that differs from its term, and what is printed there?",
 "Position 16; printed block 988, not 987",
 "Write the blocks in a row and face them with your register.",
 "The blocks match the register through 610 at position 15. The next block is 988, while T(16) = 987. A carry from the wider term after it has raised the block by one.","recomputation"),
C(15,1,"The Lonely Square",
 "Squares are rare guests in the hidden sequence. A proved theorem, printed on the card, closes the door after a certain point. Your register handles the rest.",
 [POS,"Theorem card: no term after position 12 is a perfect square.","Last position to check = 12"],
 "Which positions hold perfect squares in the whole hidden sequence?",
 "Positions 1, 2 and 12 (1, 1 and 144)",
 "Check the register to position 12; the card settles everything later.",
 "Up to position 12 the squares are 1 at position 1, 1 at position 2 and 144 at position 12. The theorem card rules out every later term.","enumeration"),
C(16,1,"Ten Terms, Eleven Times",
 "A merchant adds ten consecutive terms and suspects a shortcut. The seventh term of the window seems to carry the whole sum. Test the suspicion on a real window.",
 [POS,"Window start = 8","Terms in window = 10","The seventh term of the window is T(14)."],
 "What is the sum of the window, and what is that sum divided by T(14)?",
 "4147; quotient 11",
 "Add the window once, then divide by its seventh term.",
 "The terms from T(8) to T(17) total 4147. The seventh term is T(14) = 377, and 4147 / 377 = 11 exactly.","recomputation"),
C(17,1,"A Large Window, Lightly",
 "Far along the table, the numbers are too large for cheerful hand addition. The shortcut from Case 16 still works. You need one term, not ten additions.",
 ["T(30) = 832040","T(31) = 1346269","Window: positions 31 to 40","Fact from Case 16: ten consecutive terms total 11 times the seventh."],
 "What is the sum of the ten terms in the window?",
 "265735987",
 "Walk from the printed pair to T(37), the seventh term of the window.",
 "From the printed pair, your rule reaches T(37) = 24157817. That is the seventh term of the window, and 11 times it is 265735987.","recomputation",True),
C(18,1,"The Intruder",
 "One entry in a copied window has been altered by a careless hand. The rest are honest. Your rule can point at the intruder without any outside help.",
 [POS,"Positions 10 to 18: 55, 89, 144, 233, 378, 610, 987, 1597, 2584","Exactly one entry is wrong."],
 "Which position is wrong, and what should it hold?",
 "Position 14; 377, not 378",
 "Check each entry against your rule and the register.",
 "Every entry matches the register except position 14. It prints 378, but the register and your rule both give 377.","enumeration"),
C(19,1,"Two Cards Overlap",
 "Two cards were cut from the same stretch of the table. Their overlap is visible, but their labels are not. Put the stretch back in its place.",
 [POS,"Card A: 144, 233, 377, 610","Card B: 377, 610, 987, 1597","Both cards show consecutive terms."],
 "From what position to what position does the combined stretch run?",
 "Positions 12 to 17",
 "Join the cards at their shared numbers, then find the first in the register.",
 "Joined, the cards read 144, 233, 377, 610, 987, 1597. The register starts 144 at position 12, so the six terms run to position 17.","enumeration"),
C(20,1,"The Rabbit Notebook",
 "An old notebook keeps an ideal count of rabbit pairs, with no deaths and no hunger. It is arithmetic in a hutch, not biology. A famous wrong answer comes from stopping too soon.",
 ["Start: 1 pair","Months 1 to 9: 2, 3, 5, 8, 13, 21, 34, 55, 89","The table follows your rule.","A year here means month 12."],
 "How many pairs are there at month 10, and how many at the end of the year?",
 "Month 10: 144 pairs; month 12: 377 pairs",
 "Continue the table three more months; do not stop at month 10.",
 "Continuing gives 144 at month 10, 233 at month 11 and 377 at month 12. The number 144 is real, but it is not the end of the year.","recomputation"),
]

CASES += [
C(21,2,"The Sum That Points Ahead",
 "Add the opening stretch of the table and the total nearly lands on a later term. The small gap is part of the pattern. A short table of sums will show it.",
 [POS,"n = 18","Wanted: T(1) + T(2) + ... + T(n)"],
 "What is the sum of the first n terms?",
 "6764",
 "Compare small sums with terms two places ahead, then use the pattern.",
 "Small sums show that the first n terms total one less than T(n+2). Here T(20) = 6765, so the sum of the first 18 terms is 6764.","recomputation"),
C(22,2,"Odd Places Only",
 "A librarian reads only the odd-numbered places and adds what she finds. Her total is not near a term of the table. It is a term of the table.",
 [POS,"Last odd position = 15","Wanted: T(1) + T(3) + ... + T(15)"],
 "What is the total, and which single term equals it?",
 "987; T(16)",
 "Try the same sum with smaller stopping points first.",
 "The odd places to 15 give 1 + 2 + 5 + 13 + 34 + 89 + 233 + 610 = 987. That is exactly T(16).","recomputation"),
C(23,2,"Even Places Only",
 "Her colleague takes the even-numbered places instead. This time the total stops just short of a term. The size of the shortfall is the clue to keep.",
 [POS,"Last even position = 14","Wanted: T(2) + T(4) + ... + T(14)"],
 "What is the total, and how does it sit beside T(15)?",
 "609; one less than T(15)",
 "Add the even places, then read T(15) from the register.",
 "The even places give 1 + 3 + 8 + 21 + 55 + 144 + 377 = 609. Since T(15) = 610, the total is one less.","recomputation"),
C(24,2,"Squares Into a Rectangle",
 "Paper squares whose sides follow your table fit together with surprising manners. Laid in order, they leave no gaps. The outline is a plain rectangle.",
 [POS,"Square sides: T(1) to T(8)","The squares are laid without overlap or gaps."],
 "What is their total area, and what rectangle do they form?",
 "714 square units; 21 by 34",
 "The largest square sets one side; the register sets the other.",
 "The areas total 714. The finished outline measures 21 by 34, and 21 times 34 is also 714, so nothing is lost.","recomputation"),
C(25,2,"One Away From a Square",
 "Multiply the neighbours of a term and compare the result with that term squared. The two numbers are huge neighbours themselves. Their gap could hardly be smaller.",
 [POS,"n = 12","Wanted: T(n-1) × T(n+1) - T(n) × T(n)"],
 "What is the value of the wanted expression?",
 "1",
 "Read the three terms from the register before multiplying.",
 "The terms are 89, 144 and 233. Now 89 × 233 = 20737 and 144 × 144 = 20736, so the difference is 1.","recomputation"),
C(26,2,"The Missing Square",
 "A stage trick cuts a board into pieces and rebuilds it as a longer rectangle. The audience seems to gain area from nowhere. Honest measuring finds a thin hidden gap.",
 ["Board: 8 by 8","Rebuilt outline: 5 by 13","The pieces themselves never change area."],
 "How much area must the hidden gap have?",
 "1 square unit",
 "Compare the area of the pieces with the area of the outline.",
 "The pieces cover 8 × 8 = 64 square units. The outline claims 5 × 13 = 65. The hidden gap must therefore have area 1.","recomputation"),
C(27,2,"Neighbours at a Distance",
 "Case 25 used the closest neighbours of a term. Now step two places away, then three. The gaps stay small and perfectly behaved.",
 [POS,"n = 12","Distances: 2, 3","For distance r, compute T(n-r) × T(n+r) - T(n) × T(n)."],
 "What gap does each distance give?",
 "Distance 2: -1; distance 3: 4",
 "Read all five terms from the register first.",
 "For distance 2, 55 × 377 - 144 × 144 = -1. For distance 3, 34 × 610 - 144 × 144 = 4. The sign turns, and the size stays tiny.","recomputation"),
C(28,2,"Doubling the Position",
 "Jumping to twice a position sounds like hard work. A printed identity turns it into one multiplication. The register supplies everything else.",
 [POS,"Identity: T(2n) = T(n) × (T(n-1) + T(n+1))","n = 11"],
 "What is T(22)?",
 "17711",
 "Read T(10), T(11) and T(12), then use the identity once.",
 "The register gives 55, 89 and 144. The identity gives 89 × (55 + 144) = 89 × 199 = 17711.","recomputation"),
C(29,2,"A Distant Term From the Middle",
 "Two modest places in the table can build a term much farther along. The identity on the card says how. No walking through every step is needed.",
 [POS,"Identity: T(m+n) = T(m) × T(n+1) + T(m-1) × T(n)","m = 12","n = 9"],
 "What term does the identity build, and what is its value?",
 "T(21) = 10946",
 "Collect the four terms named by the identity before computing.",
 "The identity needs T(12) = 144, T(10) = 55, T(11) = 89 and T(9) = 34. It gives 144 × 55 + 89 × 34 = 10946, which is T(21).","recomputation"),
C(30,2,"The Number That Contains Itself",
 "The ratios in Part 1 were chasing a number with a strange habit. It is one more than its own reciprocal. That single sentence is enough to catch it exactly.",
 ["The hidden number x is positive.","Equation: x = 1 + 1/x","Give the decimal to 6 places."],
 "What is x exactly, and what is its rounded decimal?",
 "(1 + √5) / 2; 1.618034",
 "Multiply the equation by x and solve the quadratic.",
 "Multiplying by x gives x squared = x + 1. The positive root is (1 + √5) / 2, which rounds to 1.618034.","recomputation",True),
C(31,2,"Powers in Two Pieces",
 "Raise the hidden number to any power and it still fits in two pieces. One piece carries x, the other is a plain integer. Your register knows both pieces.",
 ["x squared = x + 1","Power = 8","Write the result as a x + b, with integers a and b."],
 "What is x to the eighth power, in that form?",
 "21x + 13",
 "Build the powers in order, replacing x squared whenever it appears.",
 "Reducing each power with x squared = x + 1 gives x to the eighth as 21x + 13. The coefficients 21 and 13 are sitting in your register.","recomputation"),
C(32,2,"A Formula Full of Roots",
 "A formula built from square roots promises to print plain integers. The roots look certain to leave a mess. They cancel with perfect manners.",
 [POS,"Formula: T(n) = (((1+√5)/2)^n - ((1-√5)/2)^n) / √5","n = 12","Use the formula exactly as printed."],
 "What integer does the formula give?",
 "144",
 "Keep full calculator precision until the final step.",
 "With n = 12 the printed formula gives 144 to full calculator precision. The register agrees: T(12) = 144.","recomputation",True),
C(33,2,"When the Machine Blinks",
 "The root formula is exact, but a computer stores only so many digits. Far along the table, its rounding finally shows. The printed run lets you catch the first blink.",
 ["Machine: double precision, formula of Case 32, rounded at the end.","n=69: exact 117669030460994, machine 117669030460994","n=70: exact 190392490709135, machine 190392490709135","n=71: exact 308061521170129, machine 308061521170130","n=72: exact 498454011879264, machine 498454011879265"],
 "At what n does the machine first disagree, and by how much?",
 "n = 71; machine is 1 too high",
 "Compare each row digit by digit from the right.",
 "Rows 69 and 70 agree completely. At n = 71 the machine prints 308061521170130 against the exact 308061521170129, so it is 1 too high.","recomputation"),
C(34,2,"How Wide Is Term One Thousand",
 "Nobody wants to write term one thousand in full. Its width is another matter, and logarithms measure width directly. The card gives every value you need.",
 ["n = 1000","log10(x) = 0.20898764025","log10(√5) = 0.34948500217","log10(T(n)) is n × log10(x) - log10(√5), up to a correction far below 0.000001."],
 "How many digits does T(1000) have?",
 "209 digits",
 "A number with logarithm 208 point something has 209 digits.",
 "The logarithm is 1000 × 0.20898764025 - 0.34948500217, about 208.638155. A whole part of 208 means 209 digits.","recomputation",True),
C(35,2,"The Pentagon's Diagonal",
 "In a regular pentagon, the diagonal and the side keep a familiar ratio. The card states the fact, so no geometry is smuggled in. Only one multiplication remains.",
 [X,"Fact card: diagonal / side = x in a regular pentagon.","Side = 10 cm","Give the diagonal to 3 decimal places."],
 "How long is the diagonal?",
 "16.180 cm",
 "Multiply the side by the hidden number.",
 "The diagonal is 10 × 1.6180339887 cm, which is 16.180339887 cm. To three decimal places that is 16.180 cm.","recomputation",True),
C(36,2,"Thirty-Six Degrees, Exactly",
 "Most cosines refuse to be written exactly with one square root. Thirty-six degrees is kinder, thanks to the pentagon. The card gives the bridge.",
 ["Fact card: cos(36 degrees) = x / 2","x = (1 + √5) / 2","Give the decimal to 6 places."],
 "What is cos(36 degrees) exactly, and what is its rounded decimal?",
 "(1 + √5) / 4; 0.809017",
 "Halve the exact form of x, then take the decimal.",
 "Half of (1 + √5) / 2 is (1 + √5) / 4. Its value is 0.809016994 and a little more, which rounds to 0.809017.","recomputation",True),
C(37,2,"The Rectangle That Remains",
 "Cut the largest square from a special rectangle and look at what is left. The leftover is smaller, yet shaped exactly like the original. That is the whole trick of the shape.",
 [X,"Rectangle: x by 1","Remove a 1 by 1 square from one end.","Give decimals to 6 places."],
 "How wide is the leftover, and what is its long side divided by its short side?",
 "Width 0.618034; ratio 1.618034",
 "The leftover width is x - 1, and x - 1 equals 1/x.",
 "The width is x - 1 = 0.618034, rounded. The leftover measures 1 by that width, and 1 divided by it returns 1.618034, the original ratio.","recomputation",True),
C(38,2,"Rectangles on Trial",
 "Four rectangles built from your table claim to match the hidden number. A tolerance is declared before any measuring, as it should be. Only honest closeness counts.",
 [X,"Tolerance: within 0.001 of x","Rectangles, long by short: 13 by 8, 21 by 13, 34 by 21, 55 by 34"],
 "Which rectangles pass the declared tolerance?",
 "55 by 34 only",
 "Compute each ratio and its distance from x; one near miss is very near.",
 "The distances are about 0.006966, 0.002649, 0.001014 and 0.000387. The 34 by 21 rectangle misses by a hair, so only 55 by 34 passes.","options",True),
C(39,2,"Arcs Are Not a Smooth Spiral",
 "Quarter circles of growing radius make a handsome spiral, but the radius jumps at every join. A smooth spiral makes no such jump. Measure one join and the difference is plain.",
 ["Arc radii at the join: 8 and 13","Curvature of a circle = 1 / radius","Fact card: the smooth spiral here has continuous curvature."],
 "How large is the curvature jump at the join, and which spiral has it?",
 "5/104; the quarter circle spiral",
 "Subtract the two curvatures as exact fractions.",
 "The curvatures are 1/8 and 1/13, and their difference is 5/104. The jump belongs to the quarter circle spiral, not to the smooth one.","recomputation"),
C(40,2,"The Hardest Number to Approach",
 "Fractions can approach any irrational number, but some numbers resist more than others. A theorem card states the best promise that works for all of them. Read the promise carefully.",
 ["Theorem card: every irrational a has infinitely many fractions p/q with |a - p/q| < 1/(√5 q²).","The card also says √5 is the largest constant that works for every irrational, and the hidden number is one of the numbers that makes it best possible.","Choices for the constant C: 2, √5, 2.3"],
 "Which choices of C keep the promise true for every irrational?",
 "2 and √5",
 "A smaller constant makes the promise weaker, and weaker is safer.",
 "Since 2 is below √5, it gives a weaker promise that still holds. The constant √5 itself holds by the card. But 2.3 is larger than √5, and the card says no larger constant works for all.","options"),
]

CASES += [
C(41,3,"One Step or Two",
 "A staircase invites a simple game: climb with single steps and double steps. Count the routes for small stairs first. Your register will start looking familiar.",
 ["Steps = 12","Each move climbs 1 step or 2 steps.","You start below step 1 and must land exactly on top."],
 "How many different routes reach the top?",
 "233 routes",
 "Count routes to each step in order, starting from the ground.",
 "Routes to the steps run 1, 2, 3, 5, 8 and onward through your table. At step 12 the count is 233.","enumeration"),
C(42,3,"The Painted Step",
 "Wet paint closes one step of a longer staircase. Routes must jump clean over it or not at all. The closed step splits the climb into two honest pieces.",
 ["Steps = 14","Forbidden step = 6","Each move climbs 1 step or 2 steps."],
 "How many routes reach the top without touching the painted step?",
 "168 routes",
 "Every legal route must jump from step 5 to step 7.",
 "There are 8 routes to step 5, then the forced jump to step 7, then 21 routes for the last seven steps. The total is 8 × 21 = 168.","enumeration"),
C(43,3,"Dominoes in a Corridor",
 "A corridor two cells wide is waiting for dominoes. Each domino covers two neighbouring cells, standing or lying. Count the coverings and watch the table return.",
 ["Board: 2 by 13","Dominoes cover 2 neighbouring cells.","Cover every cell exactly once."],
 "How many coverings are there?",
 "377 coverings",
 "Look at the first column: one standing domino, or two lying ones.",
 "Counting boards by their length gives 1, 2, 3, 5, 8 and onward. A board 13 columns long has 377 coverings.","enumeration"),
C(44,3,"Squares and Dominoes",
 "A narrow strip can be paved with small squares and dominoes. The paving crew wants every possible pattern counted. Small strips teach the pattern quickly.",
 ["Strip length = 15","Tiles: squares of length 1, dominoes of length 2","Cover the strip exactly, in a single row."],
 "How many patterns are there?",
 "987 patterns",
 "Sort patterns by the tile at the left end.",
 "Pattern counts for lengths 1, 2, 3, 4 run 1, 2, 3, 5, following your table. At length 15 the count is 987.","enumeration"),
C(45,3,"The Board With a Hole",
 "One whole column is missing from a domino board. The hole looks like damage, but it is also a gift. It cuts the counting into two smaller boards.",
 ["Board: 2 by 12","Removed column = 6","Dominoes cover 2 neighbouring cells; cover all that remain."],
 "How many coverings does the damaged board have?",
 "104 coverings",
 "Count the board on each side of the hole, then combine.",
 "The left board is 2 by 5, with 8 coverings. The right board is 2 by 6, with 13 coverings. Together they give 8 × 13 = 104.","enumeration"),
C(46,3,"Passwords Without a Pair",
 "A lock accepts strings of zeros and ones, with one rule of taste. Two ones may never stand side by side. This lock also insists on how the string begins.",
 ["Length = 12","Symbols: 0 and 1, never two 1s side by side","First symbol = 1"],
 "How many passwords does the lock accept?",
 "144 passwords",
 "The first two symbols are forced; count what remains.",
 "The string must open 1, 0. The remaining ten places form any legal string, and those number 144. So the lock accepts 144 passwords.","enumeration"),
C(47,3,"Chairs With Breathing Room",
 "Twelve chairs stand in a row and four guests want elbow room. Nobody may sit directly beside anybody else. Count the seating patterns, not the guests.",
 ["Chairs = 12","Guests = 4","No two guests sit in neighbouring chairs; guests are not distinguished."],
 "How many seating patterns are there?",
 "126 patterns",
 "Set aside one empty chair after each guest but the last.",
 "Reserving the forced gaps leaves 9 chairs from which to choose 4. That choice can be made in 126 ways.","enumeration"),
C(48,3,"A Subset With Conditions",
 "From the numbers one to thirteen, choose a set with no neighbours inside it. Two conditions are pinned to the board before you start. The rest is careful counting.",
 ["Numbers: 1 to 13","No two chosen numbers are consecutive.","13 is chosen; 1 is not chosen."],
 "How many such sets are there?",
 "144 sets",
 "Choosing 13 also removes 12; see what numbers remain free.",
 "With 13 in and 1 out, the free numbers are 2 to 11, ten in a row. Legal choices from ten in a row number 144.","enumeration"),
C(49,3,"Compositions With Four Twos",
 "Write a number as an ordered list of ones and twos. Order matters here, so lists that look alike may still differ. This time the number of twos is fixed.",
 ["Total = 15","Parts: 1s and 2s, in order","Exactly 4 parts are 2s."],
 "How many such lists are there?",
 "330 lists",
 "Work out how many parts the list has, then place the twos.",
 "Four twos use 8, leaving seven ones, so the list has 11 parts. Choosing which 4 parts are twos can be done in 330 ways.","enumeration"),
C(50,3,"Short and Long Syllables",
 "Old Indian studies of verse counted metres built from short and long syllables. The counting is far older than this book. Here the metre must open with a long syllable.",
 ["Total length = 12","Short syllable = 1, long syllable = 2","The first syllable is long."],
 "How many metres are there?",
 "89 metres",
 "Fix the opening syllable, then count metres of what remains.",
 "After the opening long syllable, length 10 remains. Metres of length 10 number 89, so the answer is 89.","enumeration"),
C(51,3,"One Board, Counted Twice",
 "A domino board can be counted by asking one sharp question about its middle. Either a clean cut runs there, or dominoes cross it. Both answers together prove an identity.",
 ["Board: 2 by 10","Question line: after column 5","Dominoes cover 2 neighbouring cells."],
 "How many coverings have a clean cut there, how many cross it, and what is the total?",
 "64 clean; 25 crossing; 89 total",
 "A clean cut leaves two boards of 5; crossing leaves two of 4.",
 "A clean cut gives 8 × 8 = 64 coverings. Crossing forces two lying dominoes and leaves 5 × 5 = 25. The total is 89.","enumeration"),
C(52,3,"The Word That Grows",
 "Two letters follow a growing rule, generation after generation. No letter is ever lost, and the word only lengthens. Count the letters before you try to write them all.",
 ["Generation 0: A","Each generation: A becomes AB; B becomes A","Generation wanted = 8"],
 "How many letters does that generation have, and how many of each kind?",
 "55 letters; 34 A and 21 B",
 "Track the two letter counts, not the whole word.",
 "The counts of A run 1, 1, 2, 3, 5 and onward, reaching 34 at generation 8. The B count is 21, so the word has 55 letters.","enumeration"),
C(53,3,"A Poem of Twenty Syllables",
 "A small poem gives each line a number of syllables from your table. Five lines are printed in the margin. The total on the cover settles the sixth.",
 [POS,"Lines 1 to 5, syllables: 1, 1, 2, 3, 5","Lines = 6","Total syllables = 20"],
 "How many syllables does the sixth line have?",
 "8 syllables",
 "Add the printed lines, then check the register as well.",
 "The printed lines use 1 + 1 + 2 + 3 + 5 = 12 syllables. The total is 20, so the sixth line has 8, exactly the next term.","recomputation"),
C(54,3,"The Stone Game",
 "Two players take stones from one pile, and the last stone wins. A greedy grab only arms your opponent. The card gives the proved way to open.",
 ["Pile = 54 stones","First move: take at least 1 stone, but not the whole pile.","Later moves: take at least 1, and at most twice the last take.","Card: write the pile as a sum of hidden terms, no two neighbours, from T(2) onward; taking the smallest part wins."],
 "What winning first take does the card give?",
 "Take 2 stones",
 "Write 54 with register terms, keeping neighbours apart.",
 "The register gives 54 = 34 + 13 + 5 + 2, with no two neighbours. The smallest part is 2, so the winning opening takes 2 stones.","enumeration"),
C(55,3,"Two Piles, One Cold Position",
 "Another game uses two piles and rewards the player who leaves a cold position. The cold positions are listed by a formula on the card. One value of the dial is yours to compute.",
 [X,"Card: cold position k is (floor(kx), floor(kx²)), for k = 1, 2, 3, and so on.","k = 7","Floor means round down to a whole number."],
 "What is the cold position for this k?",
 "(11, 18)",
 "Compute kx and kx² before rounding anything down.",
 "Here 7x is about 11.326 and 7x² is about 18.326. Rounding both down gives the cold position (11, 18).","recomputation",True),
C(56,3,"The Calendar Machine",
 "Calendars and continued fractions run on the same machine. A leap year rule is just a fraction wearing a coat. Feed the fraction in and read the dials.",
 ["Leap fraction: 97/400","Write it as [0; a, b, c], meaning 1/(a + 1/(b + 1/c)).","All of a, b, c are positive integers."],
 "What are a, b and c?",
 "[0; 4, 8, 12]",
 "Divide, keep the remainder, and turn the fraction over each time.",
 "The steps give 400/97 = 4 with remainder 12, then 97/12 = 8 with remainder 1, then 12. So the fraction is [0; 4, 8, 12].","recomputation"),
C(57,3,"The Best Small Fraction",
 "A calendar maker wants leap days without a huge cycle. The target is printed, and so is the largest cycle allowed. Closeness, not tradition, decides.",
 ["Target = 0.24219 leap days per year","Denominator at most 33","Closeness means the smallest absolute difference from the target."],
 "Which fraction with an allowed denominator is closest?",
 "8/33",
 "For each denominator, only the numerator nearest the target can win.",
 "The serious candidates include 7/29 and 8/33. Their distances from the target are about 0.000811 and 0.000234, and no allowed fraction beats 8/33.","enumeration",True),
C(58,3,"A Cap on Dominoes",
 "The paving crew returns, but dominoes are now in short supply. Squares are plentiful and the strip is long. Count by how many dominoes actually get used.",
 ["Strip length = 14","Tiles: squares of length 1, dominoes of length 2","At most 2 dominoes may be used."],
 "How many patterns are there?",
 "80 patterns",
 "Count the patterns with no domino, one domino and two dominoes.",
 "With no domino there is 1 pattern, with one there are 13, and with two there are 66. The total is 80.","enumeration"),
C(59,3,"Two Flights and a Landing",
 "A staircase breaks into two flights with a landing between them. Everyone must stop on the landing, so no jump crosses it. Count each flight on its own.",
 ["First flight = 9 steps","Second flight = 8 steps","Each move climbs 1 step or 2 steps; the landing is compulsory."],
 "How many full routes are there?",
 "1870 routes",
 "Routes for the flights combine by multiplication.",
 "The first flight has 55 routes and the second has 34. Any first route joins any second, giving 55 × 34 = 1870.","enumeration"),
C(60,3,"The Tournament of Counts",
 "Four counting problems walk into the final of Part 3. They look like strangers: stairs, dominoes, passwords and sets. The scoreboard has room for only one number.",
 [POS,"Stairs of 12 steps, moves of 1 or 2","Domino coverings of a 2 by 12 board","Strings of length 11 over 0 and 1, never two 1s side by side","Sets from 1 to 11 with no two consecutive numbers"],
 "What number do all four counts share, and where does it stand in the hidden sequence?",
 "233; position 13",
 "Count one problem honestly, then test the others against it.",
 "The stairs give 233 routes. The board, the strings and the sets also give 233 each, and the register places 233 at position 13.","enumeration"),
]

# ---------- verificacao: cada resposta sai dos dados impressos ----------
def T(n):
    a,b=1,1
    if n<=2: return 1
    for _ in range(3,n+1): a,b=b,a+b
    return b
def gen(a,b,n):
    s=[a,b]
    while len(s)<n: s.append(s[-1]+s[-2])
    return s[:n]
def line(c,prefix):
    return next(l for l in c["data"] if l.startswith(prefix))
def ints(s): return [int(v) for v in re.findall(r"-?\d+",s)]
def after_colon(c,prefix): return ints(line(c,prefix).split(":",1)[1])
def val(c,label):
    return int(re.search(r"=\s*(-?\d+)",line(c,label)).group(1))
def fval(c,label):
    return float(re.search(r"=\s*(-?\d+\.\d+)",line(c,label)).group(1))
def pairs_fit(seq,lo,hi):
    return [(a,b) for a in range(lo,hi+1) for b in range(lo,hi+1)
            if all(seq[i]==a*seq[i-1]+b*seq[i-2] for i in range(2,len(seq)))]
def stairs(n,forbidden=None):
    @lru_cache(None)
    def f(p):
        if p==n: return 1
        return sum(f(p+m) for m in (1,2) if p+m<=n and p+m!=forbidden)
    return f(0)
def tilings2(n):
    @lru_cache(None)
    def f2(col,mask,nxt):
        if mask==3: return f3(col+1,nxt)
        r=0 if not mask&1 else 1
        total=0
        if mask==0: total+=f3(col+1,nxt)
        if col+1<n and not nxt&(1<<r): total+=f2(col,mask|(1<<r),nxt|(1<<r))
        return total
    @lru_cache(None)
    def f3(col,mask):
        return int(mask==0) if col==n else f2(col,mask,0)
    return f3(0,0)
def strip(n,maxdom=None):
    @lru_cache(None)
    def f(left,used):
        if left==0: return 1
        t=f(left-1,used)
        if left>=2 and (maxdom is None or used<maxdom): t+=f(left-2,used+1)
        return t
    return f(n,0)
def compositions(n,twos=None,first=None):
    @lru_cache(None)
    def f(left,used,started):
        if left==0: return int(twos is None or used==twos)
        t=0
        for m in (1,2):
            if m<=left and (started or first is None or m==first):
                t+=f(left-m,used+(m==2),True)
        return t
    return f(n,0,False)
def position_of(v,upto=60):
    hits=[i for i in range(1,upto+1) if T(i)==v]; assert hits; return hits[0]

def expected(c):
    n=c["n"]
    if n==1:
        seq=after_colon(c,"Positions 1"); lo,hi=ints(line(c,"Each multiplier"))[-2:]
        ps=pairs_fit(seq,lo,hi); assert len(ps)==1
        a,b=ps[0]; return f"1 pair; next term {a*seq[-1]+b*seq[-2]}"
    if n==2:
        toks=line(c,"Positions 1").split(":",1)[1].strip().split(", ")
        known=[None if t=="?" else int(t) for t in toks]
        lo,hi=ints(line(c,"Each multiplier"))[-2:]; seqs=[]
        for a in range(lo,hi+1):
            for b in range(lo,hi+1):
                s=known[:2][:]
                while len(s)<len(known): s.append(a*s[-1]+b*s[-2])
                if all(k is None or k==v for k,v in zip(known,s)): seqs.append(s)
        assert len(seqs)==1; s=seqs[0]
        holes=[i+1 for i,k in enumerate(known) if k is None]
        return "; ".join((f"Position {h} = {s[h-1]}" if i==0 else f"position {h} = {s[h-1]}") for i,h in enumerate(holes))
    if n==3:
        win=after_colon(c,"Positions 4"); lo,hi=ints(line(c,"Each multiplier"))[-2:]
        surv=[k for k in "ABC" if pairs_fit(after_colon(c,f"Claim {k}")+win,lo,hi)]
        assert len(surv)==1; return f"Claim {surv[0]} only"
    if n==4:
        win=after_colon(c,"Window:"); lo,hi=ints(line(c,"The window"))[-2:]
        hits=[i for i in range(lo,hi+1) if [T(i+j) for j in range(len(win))]==win]
        assert len(hits)==1; return f"Position {hits[0]}"
    if n==5:
        p5,p8=val(c,"Position 5"),val(c,"Position 8")
        hits=[(a,b) for a in range(1,201) for b in range(1,201)
              if gen(a,b,8)[4]==p5 and gen(a,b,8)[7]==p8]
        assert len(hits)==1; return f"{hits[0][0]} and {hits[0][1]}"
    if n==6:
        ev=[i for i in range(1,val(c,"Terms checked")+1) if T(i)%2==0]
        k=val(c,"Even term wanted")
        return f"{len(ev)} even terms; the {k}th is at position {ev[k-1]}"
    if n==7:
        d=val(c,"Divisor")
        ps=[i for i in range(1,val(c,"Terms checked")+1) if T(i)%d==0]
        assert ps==list(range(d,ps[-1]+1,d))
        return f"{len(ps)} terms; positions {ps[0]}, {ps[1]}, {ps[2]}, ..., {ps[-1]}"
    if n==8:
        a,b=after_colon(c,"Sister opening"); k=val(c,"n")
        v=gen(a,b,k)[-1]; assert v==T(k-1)+T(k+1)
        return f"{v}; it equals T({k-1}) + T({k+1})"
    if n==9:
        x=fval(c,"The hidden number")
        return "; ".join(f"n = {k} {'above' if T(k+1)/T(k)>x else 'below'}"
                         for k in after_colon(c,"n values"))
    if n==10:
        pl=val(c,"Decimal places")
        goal=float(re.search(r"(\d+\.\d+)",line(c,"Success")).group(1))
        k=next(i for i in range(1,80) if round(T(i+1)/T(i),pl)==goal)
        return f"n = {k}"
    if n==11:
        v=Fraction(val(c,"Start"))
        for _ in range(val(c,"Moves")): v=1+1/v
        return f"{v.numerator}/{v.denominator}"
    if n==12:
        s=sum(after_colon(c,"Diagonal")); return f"{s}; position {position_of(s)}"
    if n==13:
        digits=re.search(r"0\.(\d+)",line(c,"1/89")).group(1)
        terms=after_colon(c,"Comparison terms"); start=ints(line(c,"The comparison"))[-1]
        for j,t in enumerate(terms):
            place=start+j
            if int(digits[place-1])!=t:
                return f"Decimal place {place}; printed digit {digits[place-1]}"
    if n==14:
        digits=re.search(r"0\.(\d+)",line(c,"1/998999")).group(1)
        size=ints(line(c,"Read blocks"))[0]
        blocks=[digits[i:i+size] for i in range(0,len(digits)-size+1,size)]
        assert blocks[0]=="000"
        for pos,blk in enumerate(blocks[1:],1):
            if int(blk)!=T(pos):
                return f"Position {pos}; printed block {int(blk)}, not {T(pos)}"
    if n==15:
        ps=[i for i in range(1,val(c,"Last position")+1)
            if math.isqrt(T(i))**2==T(i)]
        return (f"Positions {ps[0]}, {ps[1]} and {ps[2]} "
                f"({T(ps[0])}, {T(ps[1])} and {T(ps[2])})")
    if n==16:
        s,k=val(c,"Window start"),val(c,"Terms in window")
        total=sum(T(i) for i in range(s,s+k)); seventh=T(s+6)
        assert total%seventh==0; return f"{total}; quotient {total//seventh}"
    if n==17:
        d={30:val(c,"T(30)"),31:val(c,"T(31)")}
        assert d[30]==T(30) and d[31]==T(31)
        lo,hi=ints(line(c,"Window:"))[-2:]
        for i in range(32,hi+1): d[i]=d[i-1]+d[i-2]
        return str(sum(d[i] for i in range(lo,hi+1)))
    if n==18:
        head,rest=line(c,"Positions 10").split(":",1); lo=ints(head)[0]
        seq=ints(rest); bad=[(lo+i,T(lo+i),v) for i,v in enumerate(seq) if v!=T(lo+i)]
        assert len(bad)==1; p,good,wrong=bad[0]
        return f"Position {p}; {good}, not {wrong}"
    if n==19:
        a,b=after_colon(c,"Card A"),after_colon(c,"Card B")
        ov=max(k for k in range(1,len(a)+1) if a[-k:]==b[:k]); seq=a+b[ov:]
        hits=[i for i in range(1,40) if [T(i+j) for j in range(len(seq))]==seq]
        assert len(hits)==1; return f"Positions {hits[0]} to {hits[0]+len(seq)-1}"
    if n==20:
        seq=after_colon(c,"Months 1")
        while len(seq)<12: seq.append(seq[-1]+seq[-2])
        return f"Month 10: {seq[9]} pairs; month 12: {seq[11]} pairs"
    if n==21: return str(sum(T(i) for i in range(1,val(c,"n")+1)))
    if n==22:
        last=val(c,"Last odd"); s=sum(T(i) for i in range(1,last+1,2))
        return f"{s}; T({position_of(s)})"
    if n==23:
        last=val(c,"Last even"); s=sum(T(i) for i in range(2,last+1,2))
        assert s==T(last+1)-1; return f"{s}; one less than T({last+1})"
    if n==24:
        lo,hi=ints(line(c,"Square sides"))
        area=sum(T(i)**2 for i in range(lo,hi+1)); assert area==T(hi)*T(hi+1)
        return f"{area} square units; {T(hi)} by {T(hi+1)}"
    if n==25:
        k=val(c,"n"); return str(T(k-1)*T(k+1)-T(k)**2)
    if n==26:
        a,b=ints(line(c,"Board:")); d,e=ints(line(c,"Rebuilt"))
        return f"{d*e-a*b} square unit"
    if n==27:
        k=val(c,"n")
        return "; ".join(f"{'Distance' if i==0 else 'distance'} {r}: {T(k-r)*T(k+r)-T(k)**2}"
                         for i,r in enumerate(after_colon(c,"Distances")))
    if n==28:
        k=val(c,"n"); v=T(k)*(T(k-1)+T(k+1)); assert v==T(2*k); return str(v)
    if n==29:
        m,k=val(c,"m"),val(c,"n")
        v=T(m)*T(k+1)+T(m-1)*T(k); assert v==T(m+k)
        return f"T({m+k}) = {v}"
    if n==30:
        x=(1+math.sqrt(5))/2; assert abs(x-(1+1/x))<1e-12
        return f"(1 + √5) / 2; {x:.6f}"
    if n==31:
        a,b=0,1
        for _ in range(val(c,"Power")): a,b=a+b,a
        return f"{a}x + {b}"
    if n==32:
        k=val(c,"n"); r=math.sqrt(5)
        v=(((1+r)/2)**k-((1-r)/2)**k)/r
        assert abs(v-round(v))<1e-9 and round(v)==T(k); return str(round(v))
    if n==33:
        for l in c["data"]:
            m=re.match(r"n=(\d+): exact (\d+), machine (\d+)",l)
            if m:
                k,ex,ma=map(int,m.groups()); assert ex==T(k)
                r=math.sqrt(5)
                assert ma==round((((1+r)/2)**k-((1-r)/2)**k)/r)
                if ma!=ex: return f"n = {k}; machine is {ma-ex} too high"
    if n==34:
        k=val(c,"n")
        lg=k*fval(c,"log10(x)")-fval(c,"log10(√5)")
        d=math.floor(lg)+1; assert d==len(str(T(k))); return f"{d} digits"
    if n==35:
        return f"{val(c,'Side')*fval(c,'The hidden number'):.3f} cm"
    if n==36:
        v=(1+math.sqrt(5))/4
        assert abs(v-math.cos(math.radians(36)))<1e-12
        return f"(1 + √5) / 4; {v:.6f}"
    if n==37:
        x=fval(c,"The hidden number"); w=x-1
        return f"Width {w:.6f}; ratio {1/w:.6f}"
    if n==38:
        x=fval(c,"The hidden number")
        tol=float(re.search(r"within (\d+\.\d+)",line(c,"Tolerance")).group(1))
        rects=[tuple(map(int,m)) for m in re.findall(r"(\d+) by (\d+)",line(c,"Rectangles"))]
        ok=[r for r in rects if abs(r[0]/r[1]-x)<=tol]; assert len(ok)==1
        return f"{ok[0][0]} by {ok[0][1]} only"
    if n==39:
        a,b=after_colon(c,"Arc radii"); d=Fraction(1,a)-Fraction(1,b)
        return f"{d.numerator}/{d.denominator}; the quarter circle spiral"
    if n==40:
        toks=line(c,"Choices").split(":",1)[1].strip().split(", ")
        vals=[math.sqrt(5) if t=="√5" else float(t) for t in toks]
        ok=[t for t,v in zip(toks,vals) if v<=math.sqrt(5)+1e-12]
        return " and ".join(ok)
    if n==41: return f"{stairs(val(c,'Steps'))} routes"
    if n==42: return f"{stairs(val(c,'Steps'),val(c,'Forbidden step'))} routes"
    if n==43:
        r,k=ints(line(c,"Board:")); assert r==2; return f"{tilings2(k)} coverings"
    if n==44: return f"{strip(val(c,'Strip length'))} patterns"
    if n==45:
        r,k=ints(line(c,"Board:")); hole=val(c,"Removed column")
        return f"{tilings2(hole-1)*tilings2(k-hole)} coverings"
    if n==46:
        k,first=val(c,"Length"),val(c,"First symbol")
        cnt=sum(1 for s in product((0,1),repeat=k) if s[0]==first
                and all(not(s[i]==s[i+1]==1) for i in range(k-1)))
        return f"{cnt} passwords"
    if n==47:
        ch,g=val(c,"Chairs"),val(c,"Guests")
        cnt=sum(1 for s in combinations(range(1,ch+1),g)
                if all(s[i+1]-s[i]>1 for i in range(g-1)))
        return f"{cnt} patterns"
    if n==48:
        lo,hi=ints(line(c,"Numbers:")); inside,outside=ints(line(c,"13 is"))
        cnt=0
        for mask in range(1<<(hi-lo+1)):
            s={lo+i for i in range(hi-lo+1) if mask>>i&1}
            if inside in s and outside not in s and all(v+1 not in s for v in s): cnt+=1
        return f"{cnt} sets"
    if n==49:
        twos=ints(line(c,"Exactly"))[0]
        return f"{compositions(val(c,'Total'),twos=twos)} lists"
    if n==50:
        return f"{compositions(val(c,'Total length'),first=2)} metres"
    if n==51:
        r,k=ints(line(c,"Board:")); cut=ints(line(c,"Question line"))[-1]
        clean=tilings2(cut)*tilings2(k-cut)
        cross=tilings2(cut-1)*tilings2(k-cut-1)
        assert clean+cross==tilings2(k)
        return f"{clean} clean; {cross} crossing; {clean+cross} total"
    if n==52:
        m=re.search(r"A becomes (\w+); B becomes (\w+)",line(c,"Each generation"))
        word=line(c,"Generation 0").split(":",1)[1].strip()
        for _ in range(val(c,"Generation wanted")):
            word="".join(m.group(1) if ch=="A" else m.group(2) for ch in word)
        return f"{len(word)} letters; {word.count('A')} A and {word.count('B')} B"
    if n==53:
        printed=after_colon(c,"Lines 1")
        v=val(c,"Total syllables")-sum(printed); assert v==T(val(c,"Lines ="))
        return f"{v} syllables"
    if n==54:
        pile=val(c,"Pile"); parts=[]; left=pile
        for i in range(30,1,-1):
            if T(i)<=left: parts.append(T(i)); left-=T(i)
        assert left==0; take=min(parts)
        @lru_cache(None)
        def win(nn,q):
            return nn>0 and any(not win(nn-k,2*k) for k in range(1,min(nn,q)+1))
        assert not win(pile-take,2*take)   # jogada vencedora, por forca bruta
        return f"Take {take} stones"
    if n==55:
        k,x=val(c,"k"),fval(c,"The hidden number")
        return f"({math.floor(k*x)}, {math.floor(k*x*x)})"
    if n==56:
        a,b=map(int,re.search(r"(\d+)/(\d+)",line(c,"Leap fraction")).groups())
        terms=[]
        while b: q,a,b=a//b,b,a-(a//b)*b; terms.append(q)
        return f"[{terms[0]}; {', '.join(map(str,terms[1:]))}]"
    if n==57:
        target=fval(c,"Target"); cap=ints(line(c,"Denominator"))[-1]
        ranked=sorted((abs(target-p/q),p,q) for q in range(1,cap+1)
                      for p in range(q+1))
        assert ranked[0][0]<ranked[1][0]
        return f"{ranked[0][1]}/{ranked[0][2]}"
    if n==58:
        cap=ints(line(c,"At most"))[0]
        return f"{strip(val(c,'Strip length'),cap)} patterns"
    if n==59:
        return f"{stairs(val(c,'First flight'))*stairs(val(c,'Second flight'))} routes"
    if n==60:
        a=stairs(ints(line(c,"Stairs"))[0])
        b=tilings2(ints(line(c,"Domino"))[1])
        k=ints(line(c,"Strings"))[0]
        d=sum(1 for s in product((0,1),repeat=k)
              if all(not(s[i]==s[i+1]==1) for i in range(k-1)))
        lo,hi=ints(line(c,"Sets"))[:2]
        e=sum(1 for mask in range(1<<(hi-lo+1))
              if not any(mask>>i&1 and mask>>(i+1)&1 for i in range(hi-lo)))
        assert a==b==d==e, (a,b,d,e)
        return f"{a}; position {position_of(a)}"
    raise KeyError(n)

FORBIDDEN=[r"\bfibonacci\b",r"\bphi\b",r"\bgolden\b",r"\bouro\b","—",
  "add the two","two previous","previous two","sum of the two","two before",
  "earlier two","two earlier","delve","moreover","furthermore","in conclusion"]
def words(s): return len(re.findall(r"\S+",s))

def main():
    assert [c["n"] for c in CASES]==list(range(1,61))
    assert all(c["part"]==(c["n"]-1)//20+1 for c in CASES)
    assert len({c["title"] for c in CASES})==60
    assert len({" ".join(c["intro"].split()[:3]).lower() for c in CASES})==60, "abertura repetida"
    for c in CASES:
        assert list(c)==["n","part","title","intro","data","question","answer",
                         "hint","solution","proof","calc"], c["n"]
        assert c["proof"] in ("enumeration","recomputation","options")
        assert isinstance(c["calc"],bool) and c["data"] and all(isinstance(d,str) for d in c["data"])
        assert 2<=len(re.findall(r"[.!?](?:\s|$)",c["intro"]))<=3, (c["n"],"frases")
        assert words(c["intro"]+" "+c["question"])<=90, (c["n"],"caso longo")
        assert words(c["hint"])<=25 and words(c["solution"])<=90, (c["n"],"teto")
        blob=" ".join([c["title"],c["intro"],*c["data"],c["question"],
                       c["answer"],c["hint"],c["solution"]]).lower()
        for pat in FORBIDDEN:
            assert not re.search(pat,blob), (c["n"],"segredo/cacoete",pat)
        got=expected(c)
        assert got==c["answer"], (c["n"],got,c["answer"])
    out=Path(__file__).with_name("casos-1-60.json")
    out.write_text(json.dumps(CASES,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    from collections import Counter
    print(f"OK 60/60 respostas conferidas; provas {dict(Counter(c['proof'] for c in CASES))}; "
          f"calc {sum(c['calc'] for c in CASES)}; segredo ausente; {out}")

if __name__=="__main__":
    main()
