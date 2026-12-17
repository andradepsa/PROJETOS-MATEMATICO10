#!/usr/bin/env python3
"""Cases 61-120. Every answer is recomputed or enumerated here from the
printed inputs; an assertion stops the build if a value or a uniqueness
claim diverges. Position 1 = 1, position 2 = 1. Research inputs are the
values recorded in ../parte-2-natureza.md, ../parte-3-cultura-mitos-aplicacoes.md
and ../parte-4-arte-telas-ciencia.md (2026-12-14)."""
import json, math, itertools, re
from pathlib import Path

F=[0,1]
for _ in range(4000): F.append(F[-1]+F[-2])   # F[n] = term at position n
H=(1+math.sqrt(5))/2                          # the hidden number
CASES=[]
def C(n,part,title,intro,data,question,answer,hint,solution,proof="recomputation",calc=False):
    CASES.append(dict(n=n,part=part,title=title,intro=intro,data=data,question=question,
                      answer=answer,hint=hint,solution=solution,proof=proof,calc=calc))
def err(r): return (r-H)/H*100
def e(r,d=2): return f"{err(r):+.{d}f}%"
def zeck(v):
    out=[]
    for p in range(40,1,-1):
        if F[p]<=v: out.append(p); v-=F[p]
    assert v==0; return out
def code(v):
    ps=zeck(v); bits=['1' if p in ps else '0' for p in range(2,max(ps)+1)]
    return ''.join(bits)+'1'
def decode(tape):
    out=[]; cur=''
    i=0
    while i<len(tape):
        cur+=tape[i]
        if cur.endswith('11'):
            body=cur[:-1]; out.append(sum(F[p] for p,b in zip(range(2,99),body) if b=='1')); cur=''
        i+=1
    assert cur==''; return out

# ---------- Part 4: codes and cycles ----------
ps=zeck(2026)
subs=[s for r in range(9) for s in itertools.combinations(range(2,19),r)
      if sum(F[p] for p in s)==2026 and all(b-a>1 for a,b in zip(s,s[1:]))]
assert subs==[tuple(sorted(ps))]
C(61,4,"The Year in Five Pieces",
 "A storekeeper writes the year with terms of the hidden sequence, never using neighbours.",
 ["Use terms from position 2 onward.","No two chosen terms are neighbours.","The total is 2026."],
 "Which terms make 2026?",
 "1597 + 377 + 34 + 13 + 5",
 "Start with the largest term that fits, then repeat on what is left.",
 "The largest term below 2026 is 1597, leaving 429. Then 377 leaves 52, 34 leaves 18, 13 leaves 5, and 5 finishes it. The positions are 17, 14, 9, 7 and 5, so no two are neighbours.","enumeration")

ps=zeck(750); assert [F[p] for p in ps]==[610,89,34,13,3,1]
C(62,4,"Coins That Skip",
 "A mint makes one coin for each term from position 2 onward. A careful clerk always takes the largest coin that fits.",
 ["Amount to pay: 750.","One coin of each size at most.","Largest coin first, every time."],
 "Which coins does the clerk hand over, and how many?",
 "6 coins: 610, 89, 34, 13, 3 and 1",
 "After 610, the remainder is 140, and 144 is too large.",
 "750 less 610 is 140. The largest coin that fits is 89, leaving 51. Then 34 leaves 17, 13 leaves 4, 3 leaves 1, and 1 closes the payment. That is six coins, and none are neighbours in the sequence.")

smaller=[s for r in range(8) for s in itertools.combinations(range(2,9),r)
         if all(b-a>1 for a,b in zip(s,s[1:]))]
best=max(sum(F[p] for p in s) for s in smaller); assert best==33
C(63,4,"Why There Is No Second Way",
 "The clerk claims the skipped coin payment is the only one of its kind. One small count carries the whole proof.",
 ["Terms below 34, from position 2: 1, 2, 3, 5, 8, 13, 21.","No two neighbours may be chosen.",
  "A: the best total is 34. B: the best total is 33. C: the best total is 32."],
 "What is the largest total below 34, and which option explains the uniqueness?",
 "33, option B",
 "Try 21 with 8, 3 and 1 before trying anything else.",
 "The best choice is 21 + 8 + 3 + 1 = 33, one short of 34. So smaller terms can never replace 34, and the same gap appears at every term. Once the largest coin is fixed, the rest is forced in the same way.","options")

ps=zeck(100); bits=''.join('1' if p in ps else '0' for p in range(11,1,-1))
assert ps==[11,6,4] and bits=='1000010100'
C(64,4,"A Hundred in Bits",
 "An engineer turns numbers into bits, one bit per term. A 1 means the term is used.",
 ["Bits run from position 11 down to position 2.","No two neighbours are used.","The number is 100."],
 "Write the ten bits.",
 "1000010100",
 "First split 100 into terms with no neighbours.",
 "100 is 89 + 8 + 3, at positions 11, 6 and 4. Reading positions 11 down to 2 gives 1, then four zeros, 1, 0, 1 and two zeros: 1000010100. No two ones touch, as promised.")

t65=code(65); assert decode(t65)==[65] and t65=='0100100011'
C(65,4,"The Word That Ends Itself",
 "A tape needs no spaces. Bits start at position 2 and rise, and one extra 1 marks the end of each word.",
 ["Number to send: 65.","Bits rise from position 2.","One extra 1 closes the word."],
 "Write the tape word for 65. Why can 11 appear only at the end?",
 "0100100011; inside the word no neighbours are used, so ones never touch",
 "Split 65 first, then read the positions upward.",
 "65 is 55 + 8 + 2, at positions 10, 6 and 3. From position 2 upward the bits are 010010001, and the closing 1 gives 0100100011. Inside, ones never touch because neighbours are banned, so the first 11 must be the end.")

tape=''.join(code(v) for v in (10,19,42)); assert decode(tape)==[10,19,42]
C(66,4,"Three Numbers, One Tape",
 "A single tape arrives with no spaces and no commas. The closing rule from the last case is all you have.",
 [f"Tape: {tape}","Bits rise from position 2 in each word.","The first 11 ends a word."],
 "Which three numbers were sent?",
 "10, 19 and 42",
 "Cut the tape every time 11 appears, then value each word.",
 f"The cuts give {code(10)}, {code(19)} and {code(42)}. Dropping each closing 1 leaves terms 2 and 8, then 1, 5 and 13, then 8 and 34. The numbers are 10, 19 and 42, with no other cut possible.","enumeration")

digits=''.join(str(F[i]%10) for i in range(1,61))
assert F[61]%10==1 and F[62]%10==1 and all(not(F[i]%10==1 and F[i+1]%10==1) for i in range(2,61))
C(67,4,"The Sixty Step Wheel",
 "Write only the last digit of every term and the sequence becomes a wheel. Here is one full turn, from position 1.",
 [digits,"Positions 61 and 62 end in 1 and 1 again.","No earlier pair repeats the start."],
 "How long is the cycle, and what is the last digit at position 125?",
 "60 steps; the last digit is 5",
 "Subtract whole turns of the wheel from 125.",
 "The start pair returns at positions 61 and 62, and not before, so the cycle has 60 steps. Position 125 is two full turns plus 5, so it matches position 5, whose term is 5. The last digit is 5.")

assert 2026%60==46 and F[2026]%10==3
C(68,4,"The Last Digit of the Year",
 "Nobody wants to write the term at position 2026 in full. Its last digit is another matter.",
 ["Last digits repeat every 60 positions.","Positions 44 to 48 end in 3, 0, 3, 3, 6."],
 "What is the last digit at position 2026?",
 "3",
 "Find what is left of 2026 after removing turns of 60.",
 "Sixty goes into 2026 thirty three times with 46 left over, since 33 times 60 is 1980. Position 2026 therefore ends like position 46. The printed window gives 3 for position 46, so the last digit is 3.")

assert 1000%300==100 and F[1000]%100==75
C(69,4,"Two Digits, Three Hundred Steps",
 "Keep two digits instead of one and the wheel grows, but it is still a wheel.",
 ["Last two digits repeat every 300 positions.","Position 100 ends in 75.","Position 200 ends in 25."],
 "What are the last two digits at position 1000?",
 "75",
 "Remove whole turns of 300 from 1000.",
 "Three turns of 300 make 900, leaving 100. Position 1000 ends exactly as position 100 does, and the data gives 75 there. The position 200 line is a decoy for anyone who removes the wrong number of turns.")

assert 2026%1500==526 and F[2026]%1000==143
C(70,4,"Three Digits Deep",
 "Three digits, a longer wheel, and the same trick. The full term at position 2026 has more than 400 digits.",
 ["Last three digits repeat every 1500 positions.","Positions 524 to 528 end in 493, 650, 143, 793, 936."],
 "What are the last three digits at position 2026?",
 "143",
 "One turn of 1500 is all you can remove.",
 "2026 less 1500 is 526, so position 2026 ends as position 526 does. In the printed window, 526 is the middle entry, 143. Notice the last digit, 3, agrees with case 68, a free check on the work.")

assert math.gcd(120,84)==12 and math.gcd(F[120],F[84])==144
C(71,4,"A Common Divisor Without the Numbers",
 "The terms at positions 120 and 84 are far too large to write here. A theorem does the work instead.",
 ["Tool: the greatest common divisor of the terms at positions m and n is the term at the greatest common divisor of m and n.",
  "Positions: 120 and 84."],
 "What is the greatest common divisor of the two terms?",
 "144",
 "Work only with the positions, never with the terms.",
 "The greatest common divisor of 120 and 84 is 12, since 120 is 10 times 12 and 84 is 7 times 12. By the printed tool, the answer is the term at position 12, which is 144. Neither huge term was ever written.")

pairs=[(6,18),(8,20),(7,28),(9,27),(10,15)]
ok=[p for p in pairs if F[p[1]]%F[p[0]]==0]; assert ok==[(6,18),(7,28),(9,27)]
C(72,4,"Who Divides Whom",
 "Positions decide divisibility too, with one small warning: the term at position 2 is 1, and 1 divides everything.",
 ["Tool, for positions above 2: one term divides another exactly when its position divides the other position.",
  "Pairs of positions: (6,18), (8,20), (7,28), (9,27), (10,15)."],
 "In which pairs does the first term divide the second?",
 "(6,18), (7,28) and (9,27)",
 "Check the positions only. Three of the five pairs pass.",
 "6 divides 18, 7 divides 28 and 9 divides 27, so those three terms divide their partners. Eight does not divide 20 and 10 does not divide 15, so those pairs fail. The warning about position 2 was not needed here, but it keeps the tool honest.")

ev=sum(F[i]%2==0 for i in range(1,301)); f5=sum(F[i]%5==0 for i in range(1,301))
both=sum(F[i]%10==0 for i in range(1,301)); assert (ev,f5,both)==(100,60,20)
C(73,4,"Three Hundred Terms at a Glance",
 "A census of the first 300 terms sounds like a week of work. Two cycles you already met finish it in a minute.",
 ["Even terms sit at every third position.","Multiples of 5 sit at every fifth position.","Positions run from 1 to 300."],
 "How many terms are even, how many are multiples of 5, and how many are both?",
 "100 even, 60 multiples of 5, 20 both",
 "Both at once means a position divisible by 3 and by 5.",
 "Every third position up to 300 gives 100 even terms. Every fifth gives 60 multiples of 5. Both conditions mean a position divisible by 15, and 300 divided by 15 is 20. Those twenty terms end in 0.")

shelf=[2,5,9,14,20,27,35,44,54,65,77,90,104,119,135,152,170,189,209,230]
def search(x):
    n=len(shelf); k=8; off=-1; probes=[]
    while k>1:
        i=min(off+F[k-2],n-1); probes.append(i)
        if shelf[i]<x: k-=1; off=i
        elif shelf[i]>x: k-=2
        else: return probes
    return probes
assert search(170)==[7,12,15,17,16]
C(74,4,"Searching With Subtraction Only",
 "An old search method for sorted lists never divides. It steps by terms of the hidden sequence, so subtraction is enough.",
 ["Labels 0 to 19 hold: 2, 5, 9, 14, 20, 27, 35, 44, 54, 65, 77, 90, 104, 119, 135, 152, 170, 189, 209, 230.",
  "Start with k = 8 and offset -1. Probe label offset plus the term at position k-2, never past 19.",
  "Too small: k drops by 1 and offset becomes the probe. Too big: k drops by 2. Target: 170."],
 "Which labels are probed, in order?",
 "7, 12, 15, 17, 16",
 "The first probe is -1 plus 8. Keep a small table of k and offset.",
 "Probe 7 holds 44, too small, so k is 7 and offset 7. Probe 12 holds 104, probe 15 holds 152, both too small. Probe 17 holds 189, too big, so k drops by 2. Probe 16 holds 170. Five probes, and no division anywhere.")

a,b=0.0,10.0; c=b-(b-a)/H; d=a+(b-a)/H; fn=lambda x:50-(x-7)**2
assert fn(c)<fn(d) and abs((b-c)-6.18034)<1e-4
C(75,4,"One Peak, Two Probes",
 "A curve rises to one peak and then falls. Two well placed probes can throw away a fixed share of the search, every time.",
 ["Interval 0 to 10. Hidden number: 1.618034.","Probes sit at 10 - 10/1.618034 and at 10/1.618034.",
  f"Curve values: {fn(c):.2f} at the left probe, {fn(d):.2f} at the right probe."],
 "Where are the probes, which part is kept, and how wide is it?",
 "Probes at 3.820 and 6.180; keep 3.820 to 10, width 6.180",
 "The higher probe tells you which side cannot hold the peak.",
 "Ten divided by 1.618034 is 6.180, so the probes are 3.820 and 6.180. The right value is higher, so the peak cannot lie left of 3.820. The kept interval runs from 3.820 to 10, width 6.180, exactly 0.618 of the start.",
 calc=True)

assert [F[k+2] for k in (5,6)]==[13,21] and F[16]<=1000<F[17]
C(76,4,"The Smallest Tree of Each Size",
 "In a famous priority queue, a node with many children must sit on a large tree. The hidden sequence sets the floor.",
 ["Tool: a node of degree k roots at least as many nodes as the term at position k+2.",
  "Degree means number of children."],
 "What are the smallest trees for degrees 5 and 6, and the largest degree possible in a queue of 1000 nodes?",
 "13 nodes, 21 nodes, and degree 14",
 "For 1000 nodes, find the largest term that still fits.",
 "Degree 5 needs the term at position 7, which is 13. Degree 6 needs position 8, which is 21. The largest term up to 1000 is 987 at position 16, so k+2 is 16 and the degree can reach 14, never 15.")

x=[None,3,1,4,1,5]
for i in range(6,12): x.append((x[i-5]+x[i-2])%10)
assert x[6:]==[4,6,8,7,3,1]
C(77,4,"A Generator With Two Delays",
 "Some random number generators look back at two fixed delays, not at their neighbours. This toy version keeps one digit.",
 ["Seeds x1 to x5: 3, 1, 4, 1, 5.","Each new digit is the digit 5 places back plus the digit 2 places back, keeping only the last digit."],
 "Write x6 to x11.",
 "4, 6, 8, 7, 3, 1",
 "Lay the digits in a row and mark the two delays before each step.",
 "x6 uses 3 and 1, giving 4. Then 1 and 5 give 6, 4 and 4 give 8, 1 and 6 give 7, 5 and 8 give 3, and 4 and 7 give 1. Real generators use far larger delays and words, but the idea is this one.")

valid=[]
for bits_ in itertools.product('01',repeat=9):
    s=''.join(bits_)
    if '11' in s: continue
    v=sum(F[p] for p,ch in zip(range(2,11),s) if ch=='1')
    if v: valid.append((s,v))
recv='000110101'
near=[(s,v) for s,v in valid if sum(a!=b for a,b in zip(s,recv))==1]
assert sorted(near)==[('000010101',84),('000100101',81)] or sorted(v for _,v in near)==[81,84]
keep=[(s,v) for s,v in near if v%7==0]; assert keep==[('000010101',84)]
C(78,4,"One Bit Went Wrong",
 "A word arrives damaged. This code alone cannot fix every error, so the sender added one check, and here it is enough.",
 ["Received bits, positions 2 to 10: 000110101.","Exactly one bit was flipped.",
  "The true word uses no neighbours, and its number is a multiple of 7."],
 "What was the true word, and what number did it carry?",
 "000010101, carrying 84",
 "Only two single flips remove the touching ones. Test both against the check.",
 "The touching ones sit at positions 5 and 6. Flipping one of them gives 000010101, worth 84, or 000100101, worth 81. No other single flip leaves a legal word. Only 84 is a multiple of 7, so the repair is unique.","enumeration")

res=[F[i]%7 for i in range(1,17)]; assert F[17]%7==1 and F[18]%7==1 and F[100]%7==3
C(79,4,"A Wheel of Sevenths",
 "Build a cycle by hand. Keep only the remainder after dividing each term by 7, starting at position 1.",
 ["Start: 1, 1. Use your rule, then keep the remainder on division by 7.","Stop when the opening pair returns."],
 "How long is the cycle, and what is the remainder at position 100?",
 "16 steps; the remainder is 3",
 "The opening pair returns sooner than most people guess.",
 "The remainders run 1, 1, 2, 3, 5, 1, 6, 0, 6, 6, 5, 4, 2, 6, 1, 0, and then 1, 1 returns. The cycle has 16 steps. Position 100 is six turns plus 4, and position 4 leaves remainder 3.")

t80=code(286); assert decode(t80)==[286] and F[1000]%100==75
C(80,4,"The Final Lock",
 "The part ends with a lock that needs both of its tools: a tape word and a cycle.",
 [f"Tape word: {t80}","Last two digits repeat every 300 positions; position 100 ends in 75.",
  "The lock is the decoded number followed by the last two digits at position 1000."],
 "What five digits open the lock?",
 "28675",
 "Decode first. The cycle half is case 69 in disguise.",
 "Dropping the closing 1, the tape marks positions 2, 5, 7, 9 and 13, worth 1, 5, 13, 34 and 233. That totals 286. Position 1000 ends as position 100 does, in 75. The lock reads 28675.")

# ---------- Part 5: the measured world (labels, not names) ----------
assert 565+41+25+1==632 and 632+136==768 and round(565/768*100,2)==73.57
C(81,5,"Seven Hundred Sunflowers",
 "A large study counted spiral families in sunflower heads and checked the counts against photographs. The pattern is strong. It is not a law.",
 ["Reliable counts: 768.","Counts from the hidden sequence: 565.","A: always. B: often, with real exceptions. C: never."],
 "What share is 565 of 768, how many counts fall outside, and which option survives?",
 "73.57%, 203 counts outside, option B",
 "Divide before you judge. The exceptions are part of the data.",
 "565 divided by 768 is 0.7357, or 73.57%. The other 203 counts include sister series and counts with no such structure. Often is proved and always is refuted by the study itself, so option B survives.","options",True)

sis=[2,1]
for _ in range(10): sis.append(sis[-1]+sis[-2])
assert 47 in sis and 76 in sis and sis[sis.index(76)+1]==123
C(82,5,"The Sunflower's Sisters",
 "Some heads in the same study followed sister series: your rule, with a different start. Three ordered pairs were recorded.",
 ["Pairs found: (76,47), (73,45) and (69,112).","One sister starts 2, 1.","Counts in the 768: 41 from that sister, 25 doubled terms, 1 from another series."],
 "Which pair belongs to the sister starting 2, 1, and what term follows its larger number?",
 "(76,47); the next term is 123",
 "Grow the sister series until the recorded numbers appear or do not.",
 "From 2, 1 the sister runs 3, 4, 7, 11, 18, 29, 47, 76, 123. So (76,47) is hers, and 123 follows 76. The other pairs belong to other starts, which is why small numbers alone impress nobody: many series cover them.")

assert 49+17+70==136 and round(136/768*100,2)==17.71
C(83,5,"The Counts That Refused",
 "The most honest line in the sunflower study is the one about heads with no such structure at all.",
 ["No such structure: 136 of 768 counts.","Of those: 49 one below a term, 17 one above, 70 other."],
 "Check the split, give the share of 768, and say how far 49 stands from 17.",
 "49 + 17 + 70 = 136; 17.71%; 49 is 32 more than 17",
 "Three small counts first, then one division.",
 "49 plus 17 plus 70 is 136, as printed. 136 divided by 768 is 0.1771, or 17.71%. The near misses lean downward: 49 below against 17 above, a gap of 32. The study found that lean hard to explain by chance alone.",calc=True)

ang=360/H**2; assert round(ang,3)==137.508 and round((5*ang)%360,2)==327.54
C(84,5,"The Angle Between Seeds",
 "In many plants, each new organ turns by about the same angle from the last. The average sits near a number you can compute.",
 ["Hidden number: 1.618034.","The smaller turn is 360 divided by its square.","Directions are read modulo 360 degrees."],
 "Compute the angle, then the direction after 5 turns.",
 "137.508 degrees; after 5 turns, 327.54 degrees",
 "Square first, divide second, and only then remove whole turns.",
 "1.618034 squared is 2.618034, and 360 divided by that is 137.508 degrees. Five turns make 687.54 degrees. Removing one full turn of 360 leaves 327.54 degrees. Plants average near this; no single seed is promised exact.",calc=True)

from fractions import Fraction
dirs={a:Fraction(a,360).denominator for a in (144,135,120)}; assert dirs=={144:5,135:8,120:3}
C(85,5,"Angles That Repeat",
 "A tidy angle is a trap. If each seed turned by a simple fraction of a circle, the directions would soon repeat and leave bare spokes.",
 ["Turns to test: 144, 135 and 120 degrees.","A turn of p/q of a circle, in lowest terms, repeats after q steps."],
 "How many distinct directions does each turn give?",
 "144 degrees gives 5, 135 gives 8, 120 gives 3",
 "Write each angle as a fraction of 360 and reduce it.",
 "144 over 360 reduces to 2/5, so five directions. 135 over 360 is 3/8, so eight. 120 over 360 is 1/3, so three. An irrational turn, like the one in case 84, never repeats exactly, which is the whole point.")

assert (F[6],F[7],F[8])==(8,13,21)
C(86,5,"Pinecone and Pineapple",
 "A teaching example counts 8 spirals one way and 13 the other on a pinecone. A typical pineapple shows the same pair, sometimes with a third family.",
 ["Counted pair: 8 and 13.","No large census with fixed rules is printed here.",
  "A: always 8 and 13. B: a real example, share unknown. C: invented."],
 "At which positions do 8 and 13 sit, what term follows, and which option is honest?",
 "Positions 6 and 7; 21 follows; option B",
 "The count is real. Ask what is missing before generalising.",
 "Eight sits at position 6 and 13 at position 7, neighbours in the sequence, with 21 next. The examples are documented, but without a large census nobody can print a percentage or the word always. Option B is the honest one.","options")

sizes=[27/3**i*10 for i in range(8)]; assert sum(s>=1 for s in sizes)==6
C(87,5,"A Cauliflower in Finite Scales",
 "The spiral cauliflower repeats its cones at smaller scales, and a 2021 study tied that to its growth network. Biology stops; mathematics does not.",
 ["Worksheet model, not a measurement: first cone 27 cm.","Each scale is one third of the one before.","Count scales of at least 1 mm."],
 "How many scales fit in the model?",
 "6 scales",
 "List the sizes in millimetres and stop below 1.",
 "In millimetres the scales run 270, 90, 30, 10, 3.33, 1.11 and then 0.37. Six scales reach at least 1 mm. A true fractal would continue forever; the plant has finite scales, and the study promises no perfect counts at every level.",calc=True)

T=[1,1]
for _ in range(12): T.append(T[-1]+T[-2])
assert T[10]==89 and T[9]==55
C(88,5,"The Drone's Family Tree",
 "A male bee has a mother and no father. A female has both. Count places in the tree, not distinct bees, since real trees can repeat individuals.",
 ["Generation 0: the drone. Generation 1: his mother.","Every place has a mother; only females have a father."],
 "How many places sit 10 generations back, and how many of them are female?",
 "89 places, 55 of them female",
 "The mothers of one generation are exactly the places of the generation before.",
 "The totals run 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, your sequence shifted by one. Ten generations back there are 89 places. Their mothers were the 55 places one step nearer, so 55 are female and 34 male.")

d=10/math.sqrt(2); assert round(d,3)==7.071 and 1.93<2<2.21
C(89,5,"Branches by Area",
 "An old notebook rule says a branch keeps its cross section when it splits. A 2011 model recovered the rule from wind loads, with an exponent between 1.93 and 2.21.",
 ["Rule: D squared equals d1 squared plus d2 squared.","Trunk diameter D = 10. The two daughters are equal."],
 "What is each daughter's diameter, and is this the hidden sequence at work?",
 "7.071 each; no, it is an area rule, and 2 lies inside the model range",
 "Equal daughters mean each square is half of 100.",
 "Each daughter has diameter 10 divided by the square root of 2, about 7.071. The exponent 2 of the old rule lies between 1.93 and 2.21, so the model supports it as an approximation. Nothing here counts terms of the hidden sequence.",calc=True)

assert round(610*H)==987
C(90,5,"Order Without Repetition",
 "Two tile shapes can cover a floor in perfect order that never repeats by translation. In large patches, the counts of the two shapes approach the hidden number.",
 ["Large patch: 610 tiles of type B.","Type A divided by type B approaches 1.618034.","A finite patch is not the limit."],
 "About how many type A tiles should you expect, and why only about?",
 "About 987; a finite patch approaches the ratio without owing it exactly",
 "Multiply, then remember what approaches means.",
 "610 times 1.618034 is 987.0, so expect about 987 tiles of type A, itself a term of the sequence. The ratio is a limit over growing patches. Any one floor is finite, with a border, so exact equality is not owed.",calc=True)

assert 2011-1982==29
C(91,5,"The Alloy of 1982",
 "In 1982 an aluminium alloy showed sharp order with no periodic repeat, which textbooks had said was impossible. The prize citation came in 2011.",
 ["A: ordered, not periodic. B: every distance in it equals the hidden ratio.",
  "C: the tilings of case 90 helped explain it. D: it was a normal crystal."],
 "Which statements are supported, and how many years separate discovery and prize?",
 "A and C; 29 years",
 "One option claims far more than any measurement could.",
 "The alloy was ordered without periodic repeat, and the non repeating tilings helped explain it, so A and C stand. No source says every distance carries the hidden ratio, and it was no normal crystal. From 1982 to 2011 is 29 years.","options")

assert 63+24+13==100 and abs(63/24-2.625)<1e-9
C(92,5,"Mineral M",
 "The same strange order was later found in a natural mineral, outside any laboratory. Its recipe is printed in full.",
 ["Recipe: Al 63, Cu 24, Fe 13.","Hidden number: 1.618034."],
 "Check that the recipe totals 100, give each share, and test Al divided by Cu against the hidden number.",
 "100 in total; 63%, 24%, 13%; 63/24 = 2.625, not the hidden number",
 "The recipe is already written out of a hundred.",
 "63 plus 24 plus 13 is 100, so the shares are 63%, 24% and 13%. Aluminium over copper is 2.625, nowhere near 1.618034. The mineral is real and remarkable; forcing the hidden number into its recipe would still be wrong.",calc=True)

C(93,5,"Two Modes Near the Edge",
 "A magnetic material was driven near a critical point, where theory predicts modes in a fixed ratio. Two modes were observed, not eight.",
 ["Predicted ratio of the two modes: the hidden number, 1.618034.","Set the lower mode to 1.000 unit.",
  "A: eight masses measured. B: two modes, ratio approaching the prediction. C: exact equality proved."],
 "What should the upper mode be, and which option states the result fairly?",
 "1.618 units; option B",
 "Approaching and equalling are different claims.",
 "With the lower mode at 1.000, the prediction puts the upper at 1.618 units. The experiment saw two modes whose ratio approached that value near the critical point. Eight masses and exact equality are both stronger than the evidence, so B.","options",True)

assert sum(F[1:9])==54
C(94,5,"Pulses Built on Purpose",
 "Engineers have built lasers and pulse trains with quasiperiodic patterns taken from the hidden sequence. Here the pattern is a choice, not a discovery about nature.",
 ["Worksheet design: block sizes are the first eight terms, positions 1 to 8.","Blocks run one after another with no gap."],
 "List the block sizes and the total length.",
 "1, 1, 2, 3, 5, 8, 13, 21; total 54",
 "You have owned these eight terms since Part 1.",
 "The first eight terms are 1, 1, 2, 3, 5, 8, 13 and 21, totalling 54. Deliberate designs like this are the cleanest evidence in the part: the builders wrote the pattern down before anyone measured it.")

mri=180/H; assert round(mri,3)==111.246 and round((4*mri)%180,2)==84.98
C(95,5,"The Scanner That Can Stop",
 "A medical scanner takes spokes of data at a fixed turn. Choose the turn well and the picture stays even whenever the scan has to stop.",
 ["Turn: 180 divided by 1.618034, read modulo 180 degrees.","This is not the plant angle of case 84."],
 "Compute the turn, then the direction of the fourth spoke after the first.",
 "111.246 degrees; 84.98 degrees",
 "Spokes have no head or tail, so 180 degrees is a full turn here.",
 "180 divided by 1.618034 is 111.246 degrees. Four turns make 444.98 degrees; removing two half turns of 180 leaves 84.98. Because the turn never repeats and spreads evenly, stopping early still leaves no large gaps.",calc=True)

steps=[180/H,180/H**2,180/H**3]; assert [round(s) for s in steps]==[111,69,42]
C(96,5,"A Ruler for Buildings",
 "An architect published a measuring system built deliberately on the hidden number and sequence. Builders, however, need whole centimetres.",
 ["Worksheet start: 180 units. This is not the published table.","Divide by 1.618034 three times, rounding only at the end."],
 "Give the three exact steps to two decimals and their buildable whole numbers.",
 "111.25, 68.75, 42.49; buildable 111, 69, 42",
 "Keep full precision until the last line, then round.",
 "180 divided by 1.618034 is 111.25. Dividing again gives 68.75, and again 42.49. Whole centimetres make them 111, 69 and 42. The system was deliberate and documented; the rounding is where exact ratios quietly leave the building site.",calc=True)

neon=[0,1,1,2,3,5,8,13,21]; assert neon[-1]+neon[-2]==34
C(97,5,"Numbers in Neon",
 "From 1970, an artist set the hidden sequence itself in neon tubes, on walls and towers. No ratio hunting is needed when the numbers are lit.",
 ["Series shown: 0, 1, 1, 2, 3, 5, 8, 13, 21.","The artist's own records document the series."],
 "What are the next two numbers, and how many signs would the extended work hold?",
 "34 and 55; 11 signs",
 "Your rule, twice. Then count the signs, including the zero.",
 "After 21 come 34 and 55. The shown series has nine signs, counting the opening 0, so the extended work holds eleven. This is the strongest kind of case in the book: the numbers are printed by the maker, not measured by an admirer.")

assert abs(err(55/34)+0.024)<0.001
C(98,5,"Bars Counted by Composers",
 "One composer left an analytical study of the hidden proportion; a section of 55 bars splits as 34 and 21. Another stated in an interview that such numbers govern durations and densities.",
 ["Section: 55 bars, split 34 + 21.","Hidden number: 1.618034.","Documents: the composer's study, and the interview."],
 "How close is 55/34 to the hidden number, and what makes this case stronger than a measured painting?",
 f"{e(55/34,3)}; the makers left documents, so intent is not guessed",
 "Terms of the sequence always land close. The paper trail is the point.",
 "55 divided by 34 is 1.617647, only 0.024% below the hidden number, as neighbouring terms always are. The strength is documentary: a study and an interview say the numbers were chosen. Part 6 shows what happens without such paper.",calc=True)

assert sum([1,1,2,3,5,8])==20
C(99,5,"A Novel and a Six Line Poem",
 "A publisher states that a celebrated poem cycle is structured on the hidden sequence. A six line form from 2006 does the same in miniature, syllable by syllable.",
 ["Poem lines: 1, 1, 2, 3, 5, 8 syllables.","The cycle's structure is stated by its publisher."],
 "How many syllables does the poem hold, and what would a seventh line add?",
 "20 syllables; a seventh line would add 13, for 33",
 "Add the lines, then extend the sequence by one term.",
 "1 plus 1 plus 2 plus 3 plus 5 plus 8 is 20 syllables. The next term is 13, so a seventh line would bring the poem to 33. Both works carry documents: the form was announced, and the publisher states the cycle's structure.")

assert 9+8+7==24
C(100,5,"The Band That Found It Late",
 "A rock band's members described using the sequence consciously, after discovering it, including a 9-8-7 pattern in the music. Fan lists add far more than the members ever claimed.",
 ["Documented: conscious use after discovery, and the 9-8-7 pattern.","Not documented: the extra claims in fan lists.",
  "A: everything fans list is proved. B: only the members' account stands. C: nothing was used."],
 "How many units do 9, 8 and 7 make together, and which option is fair?",
 "24 units; option B",
 "Separate the interview from the internet.",
 "Nine plus eight plus seven is 24 units. The members' own account supports conscious use after discovery, including that pattern. It does not certify every number a fan can find in a long record, so option B is the fair one.","options")

# ---------- Part 6: two axes, tolerance first and a document ----------
TOL1="Tolerance, set before measuring: 1% of the hidden number 1.618034."
TOL2="Tolerance, set before measuring: 2% of the hidden number 1.618034."
assert abs(err(16/9)-9.87)<0.01 and abs(math.sqrt(4/3*2.35)-1.7701)<0.001
C(101,6,"The Television Promise",
 "The widescreen television is said to hide the hidden number. Its own standard tells a better story.",
 [TOL1,"Screen: 16 by 9.","Document: the standard was a compromise rectangle, the geometric mean of 4/3 and 2.35, rounded to 16:9."],
 "Test the number, then the document. What is the verdict?",
 f"16/9 = 1.7778, {e(16/9)}, outside tolerance; the document gives a compromise, so the claim is a myth",
 "Both axes must pass. Here neither does.",
 "16 divided by 9 is 1.7778, about 9.87% above the hidden number, far outside the 1% set in advance. The document explains 16:9 as a compromise between older and wider formats. Number and paper agree: myth.",calc=True)

assert abs(err(2622/1206)-34.37)<0.01
C(102,6,"The Phone in Your Pocket",
 "Phones grew taller while the legend stayed the same size. One current model is printed here in full.",
 [TOL1,"Screen: 2622 by 1206 pixels.","Document: no maker document claims the hidden number."],
 "Compute the ratio and the error, and give the verdict.",
 f"2.1741, {e(2622/1206)}; far outside tolerance, no document, myth",
 "Compare with case 101 before deciding which screen is closer.",
 "2622 divided by 1206 is 2.1741, about 34.37% above the hidden number. That is much farther than the television, and no document claims otherwise. Modern phones did not drift toward the legend; they walked away from it.",calc=True)

assert abs(err(1.6)+1.11)<0.01 and abs(err(85.60/53.98)+1.99)<0.01
C(103,6,"Close, and That Is All",
 "A monitor format and a bank card both land near the hidden number. This case exists to show why near is not enough.",
 [TOL2,"Monitor 16 by 10. Card 85.60 by 53.98 mm.",
  "Document: the monitor was sold for workspace, two pages side by side; no document ties either format to the hidden number."],
 "Test both numbers and give the honest verdict.",
 f"Monitor 1.6000 ({e(1.6)}), card 1.5858 ({e(85.60/53.98)}); both inside 2%, neither proved deliberate",
 "Passing the number is only the first axis.",
 "The monitor is 1.11% low and the card 1.99% low, so both pass the 2% set in advance. But the documents speak of workspace and a card standard, never the hidden number. Verdict: close, intention not proved. One axis is never a verdict.",calc=True)

assert abs(297/210-1.414286)<1e-6 and abs(err(297/210)+12.59)<0.01
C(104,6,"The Sheet of Paper",
 "Standard paper is often dragged into the legend. It has a real mathematical secret, just a different one.",
 [TOL1,"Sheet: 297 by 210 mm.","Document: the system is built on the square root of 2, so halving keeps the shape."],
 "Test the hidden number, then test the square root of 2.",
 f"297/210 = 1.4143, {e(297/210)} from the hidden number, but within 0.01% of the square root of 2; myth here, real design there",
 "A ratio can be designed and still not be yours.",
 "297 divided by 210 is 1.4143, about 12.59% below the hidden number and almost exactly the square root of 2. That is why a halved sheet keeps its shape. The document and the number point to the same, different, constant.",calc=True)

half=755.79/2; apo=math.hypot(481.4,half)
assert abs(err(apo/half))<1 and abs((4*755.79/481.4-2*math.pi)/(2*math.pi)*100)<1
C(105,6,"The Pyramid of Two Constants",
 "With a loose tolerance, one monument can prove two constants at once. The printed measures are the disputed ones from the critical literature.",
 [TOL1,"Base 755.79 feet, height 481.4 feet.","Document: none from the builders; the famous early account came some two thousand years later, with wrong dimensions."],
 "Test the slant height over half the base, and four bases over the height against 2 pi.",
 f"About 1.6195 ({e(apo/half)}) and about 6.280, within 1% of 2 pi; both pass, neither proved",
 "If two rival constants both pass, the tolerance is doing the work.",
 "The slant height is about 612.0 feet, and over half the base that is 1.6195, inside 1%. Four bases over the height is 6.280, also inside 1% of 2 pi. With no builders' document, both are coincidences until proved otherwise.",calc=True)

w=101+3.75/12; h=45+1/12
assert abs(228/w-2.25)<0.001 and abs(w/h-2.25)<0.005
C(106,6,"Nine to Four in Athens",
 "The famous temple is drawn inside the hidden rectangle in a thousand posters. Its obvious measures say something simpler and better.",
 [TOL1,"Length 228 feet, width 101 feet 3.75 inches, height 45 feet 1 inch.",
  "Document: no Greek evidence for the hidden number here; the idea dates from the 1850s."],
 "Compute length over width and width over height. What proportion is really there?",
 "About 2.250 and 2.247, both 9/4, nowhere near 1.618034; myth",
 "Convert the inches before dividing.",
 "Length over width is about 2.250 and width over height about 2.247. Both are 9 to 4, a proportion of whole numbers, and both miss the hidden number by a wide margin. The posters survive only by choosing their rectangle after the fact.",calc=True)

assert 24/4==6 and 24/8==3 and 24/5==4.8
C(107,6,"The Man in the Circle",
 "The drawing comes with its own text, and the text is the document. It speaks in simple fractions from start to finish.",
 [TOL1,"Height 24 palms. Shoulders 1/4, chin to crown 1/8, elbow to fingertip 1/5 of the height.",
  "Document: the artist's text lists whole number ratios only."],
 "Give the three measures in palms, and test height over shoulders.",
 "6, 3 and 4.8 palms; height over shoulders is 4, not the hidden number; myth",
 "The document does the arithmetic for you.",
 "A quarter of 24 is 6, an eighth is 3, and a fifth is 4.8 palms. Height over shoulders is exactly 4. The artist wrote fractions of whole numbers and never the hidden number, so both axes refuse the legend.")

C(108,6,"The Patented Mask",
 "A face mask built from pentagons was patented in 1997 and sold as a universal ideal. This case judges the claim, never any reader's face.",
 [TOL1,"Pentagon geometry: diagonal over side equals the hidden number exactly.",
  "Document: a patent, which is not a clinical trial. Later studies found the mask fits a narrow, biased sample and no convincing link to facial ideals."],
 "Which axis passes, which fails, and what is the verdict on the universal ideal?",
 "The geometry passes exactly; the evidence fails; the universal ideal is a myth",
 "A patent proves an application was filed. Ask what else it proves.",
 "Pentagons really do carry the hidden number, so the number axis passes exactly. The document is a patent, not validation, and later studies report sample bias and no convincing link to ideals. Exact geometry cannot rescue an unsupported claim about people.","options")

assert round(1/12*100,1)==8.3
C(109,6,"Navels, Fingers and Many Tries",
 "A body offers ratios without end, so some will land near any number you like. One careful study of finger bones counted its tries.",
 ["Tolerance, set before testing: the hidden number 1.618034 inside the 95% interval.","Finger bones: 12 ratios tested, the hidden number inside the 95% interval for 1.",
  "A review reports navel averages near the hidden number in some samples, with the primary data not rechecked here.",
  "Document: no design document can exist; the test is the full count of tries."],
 "What share of the finger ratios passed, and why does one hit prove so little?",
 "1 of 12, about 8.3%; with many ratios on offer, some hit by chance, so the general claim is a myth",
 "Count the misses. They are data too.",
 "One ratio in twelve is about 8.3%, and eleven misses came with it. Test enough ratios between 1 and 2 and a few will land near the hidden number by chance. A sample average near it is not a law for every body.",calc=True)

assert abs(err(1.310)+19.04)<0.05 and round(1.310**4,3)==2.945 and round(H**4,3)==6.854
C(110,6,"Eighty Shells",
 "The chambered shell is the poster child of the legend. Eighty museum shells were actually measured.",
 [TOL1,"Mean growth per quarter turn: 1.310, over 80 shells.",
  "Document: the measurement study itself; no design document can exist for a shell."],
 "Test 1.310, then compare growth over a full turn with the hidden spiral.",
 f"1.310 is {e(1.310)}, far outside; a full turn grows 2.945 times against 6.854; myth",
 "Raise both numbers to the fourth power and the gap becomes visible.",
 "1.310 sits about 19% below the hidden number, far outside the 1% set in advance. Over a full turn the shell grows 2.945 times, while the hidden spiral would grow 6.854 times. It is a logarithmic spiral, one of a wide family.",calc=True)

grow=lambda a: math.exp(math.tan(math.radians(a))*math.pi/2)
assert round(grow(12),3)==1.396 and round(grow(23),3)==1.948
C(111,6,"Galaxies Between the Peaks",
 "If the hidden number ruled spiral galaxies, their pitch angles would pile up at 17.03 degrees. A survey of 4378 galaxies looked.",
 ["Tolerance, set before measuring: a peak within 1 degree of 17.03.",
  "Measured peaks: 12 degrees and 23 degrees.","Document: the survey; nature leaves distributions, not intentions."],
 "Where does 17.03 fall, and what growth per quarter turn do the two peaks give?",
 "Between the peaks, at neither; 1.396 and 1.948 against 1.618; myth as a law",
 "One galaxy near 17 degrees is not a peak.",
 "The distribution has two peaks, 12 and 23 degrees, and 17.03 falls in the valley between them. Their growth per quarter turn is 1.396 and 1.948, on either side of 1.618. A single pretty galaxy cannot outvote 4378.",calc=True)

assert abs(err(69/43.5)+1.97)<0.01 and abs(err(45/43.5)+36.07)<0.01
C(112,6,"With Towers, Without Towers",
 "A great west front passes or fails depending on where you stop the tape. That freedom is the whole trick.",
 [TOL2,"Width 43.5 m. Height 69 m with towers, 45 m without.",
  "Document: no builders' document claims the hidden number."],
 "Test both heights and give the verdict.",
 f"With towers 1.5862 ({e(69/43.5)}), inside 2%; without, 1.0345 ({e(45/43.5)}); chosen endpoints, not proved",
 "Decide the endpoints before measuring, or the building decides for you.",
 "With towers the ratio is 1.5862, inside the 2% tolerance. Without them it is 1.0345, nowhere close. Since the endpoints were chosen by the claimant and no document supports them, the honest verdict is not proved.",calc=True)

cn=[553.33/x for x in (342,346,351)]
assert abs(err(cn[0]))<0.05 and abs(err(cn[1]))>1 and abs(err(cn[2]))>1
C(113,6,"The Tower of Three Levels",
 "A tall tower offers several official levels to divide by. One of them lands almost exactly on the hidden number.",
 [TOL1,"Height 553.33 m. Levels at 342, 346 and 351 m; 342 is a rounded whole number.",
  "Document: no design document claims the hidden number."],
 "Test all three levels. How many pass, and what is the verdict?",
 f"{e(cn[0])}, {e(cn[1])} and {e(cn[2])}; one of three passes, by selection, not proved",
 "Three tries, one hit. You have met this pattern before.",
 "Dividing by 342, 346 and 351 gives errors of about -0.01%, -1.16% and -2.57%. Only the rounded level passes the 1% set in advance, and no document says it was meant to. Selection can manufacture a near perfect hit.",calc=True)

assert abs(err(278.5/172.5)+0.22)<0.01 and abs(err(149.9/99.7)+7.08)<0.01
C(114,6,"Two Canvases",
 "One Renaissance canvas lands very close to the hidden number. A later canvas, also claimed, does not. The museums print both sizes.",
 [TOL1,"Canvas V: 278.5 by 172.5 cm. Canvas S: 149.9 by 99.7 cm.",
  "Document: none for either painter claims the hidden number."],
 "Test both, and say what simple ratio canvas S really sits near.",
 f"V is 1.6145 ({e(278.5/172.5)}), close but not proved deliberate; S is 1.5035 ({e(149.9/99.7)}), near 3/2; myth for S",
 "Close without a document has a name in this part, and it is not proved.",
 "Canvas V gives 1.6145, inside 1%, but no document shows intent, and enough canvases will produce one such hit. Canvas S gives 1.5035, about 7% low and close to 3 to 2. Same legend, two different failures.",calc=True)

assert abs(err(267/166.7)+1.01)<0.01
C(115,6,"The Ruler That Was Never Used",
 "One painter of grids left a clear account of his method. Another canvas lands near the hidden number, with a museum page that says nothing about intent.",
 [TOL2,"Canvas D: 267 by 166.7 cm.",
  "Document: the grid painter used no ruler and no formula, by the museum's account; for canvas D, dimensions only."],
 "Test canvas D, and give both verdicts.",
 f"1.6017 ({e(267/166.7)}), inside 2% but intent not proved; the grids are a myth by the painter's own method",
 "A document can also testify against a claim.",
 "Canvas D gives 1.6017, about 1% low and inside the 2% set in advance, yet the museum documents size, not intent. The grid painter's recorded method rules out a hidden formula outright. One plausible, one myth, decided by paper.",calc=True)

C(116,6,"The Note Counted Twice",
 "A piano octave is said to hide 13, 8, 5, 3 and 2. Count the keys under your hand and watch where the 13 comes from.",
 ["Tolerance, set before counting: exact counts only.",
  "One octave: 12 distinct keys, 7 white and 5 black, the black in groups of 2 and 3.",
  "Document: no maker's document claims the sequence."],
 "Where does 13 come from, and what is the verdict?",
 "13 counts the repeated top note twice; the real counts are 12, 7, 5, 2, 3; myth",
 "Count distinct keys, then count with both ends included.",
 "An octave holds 12 distinct keys. The famous 13 appears only by counting the top note, which begins the next octave, as well as the bottom one. Seven white keys break the pattern anyway, and no document supports it. Myth by double counting.")

assert abs(err(34/20)-5.07)<0.01 and abs(err(34/21))<0.1
C(117,6,"The Invented Twenty One",
 "The molecule of heredity is claimed for the legend with two numbers, 34 and 21. Only one of them is the measured one.",
 [TOL1,"Measured: about 34 angstroms per turn, about 20 across.",
  "Document: the structural measurements; 21 appears in the legend, not in them."],
 "Test 34/20 and 34/21. What did the legend change?",
 f"34/20 = 1.700 ({e(34/20)}), outside; 34/21 = 1.619, inside; the legend replaced the measured 20 with 21; myth",
 "One unit, quietly moved, is the whole case.",
 "The measured ratio is 1.700, about 5% above the hidden number and outside tolerance. Swapping the measured 20 for 21 gives 1.619 and a pass. When a claim needs the data edited, the verdict writes itself.",calc=True)

assert [round(100/H**k,1) for k in (3,2,1)]==[23.6,38.2,61.8]
C(118,6,"Lines on a Market Chart",
 "Traders draw retracement lines from the hidden number and expect prices to respect them. A peer reviewed test used three equity indices.",
 ["Tolerance, set before testing: the lines must beat random levels.",
  "Levels: 23.6%, 38.2%, 61.8% of a move.",
  "Document: the study found no empirical support; prices bounced at these and at random levels alike."],
 "A price rises from 100 to 200. Where is the 61.8% retracement, and what is the verdict on its power?",
 "138.2; the arithmetic is real, the predictive power is a myth in that test",
 "Separate drawing a line from the line doing anything.",
 "A 61.8% retracement of a 100 point rise gives 200 less 61.8, which is 138.2. The levels truly come from the hidden number. Across three indices they predicted no better than random levels, so the power, not the arithmetic, is the myth.",calc=True)

C(119,6,"Circles Over a Logo",
 "Viral diagrams cover famous logos with circles in the hidden ratio. The circles are drawn after the logo, with endpoints chosen to fit.",
 [TOL1,"No endpoints were fixed before the overlays were drawn.",
  "Document: one designer is quoted saying the mark was drawn largely freehand; no official document claims the hidden number for the other.",
  "A: circles prove the ratio. B: untestable as drawn, and the paper says no. C: logos cannot be measured."],
 "Which option is fair, and why?",
 "Option B; without fixed endpoints there is no test, and the documents do not support the claim",
 "Ask what was fixed before the circles appeared.",
 "A tolerance means nothing until the endpoints are fixed in advance, and here they were chosen to fit. The quoted designer describes freehand work, and no official document helps the other mark. Circles are not a ratio, so option B.","options")

rows=[("A neon series","pass","strong"),("B television 16:9","fail","against"),
      ("C canvas V","pass","none"),("D tower level 342","pass","none"),
      ("E scanner turn","pass","strong"),("F shell of 80","fail","against"),
      ("G sheet of paper","fail","against"),("H canvas D","pass","none"),
      ("I universal mask","pass","against"),("J non repeating tiles","pass","strong")]
def verdict(num,ev):
    return "myth" if (num=="fail" or ev=="against") else ("proved" if ev=="strong" else "plausible")
groups={v:[r[0][0] for r in rows if verdict(r[1],r[2])==v] for v in ("proved","plausible","myth")}
assert groups=={"proved":["A","E","J"],"plausible":["C","D","H"],"myth":["B","F","G","I"]}
C(120,6,"The Final Tribunal",
 "Ten claims return for judgement. The table and the criteria are printed in full, so the verdicts are forced, not matters of taste.",
 ["Criteria: proved = number passes its stated tolerance and evidence is strong.",
  "Plausible = number passes, no document of intent. Myth = number fails, or evidence stands against.",
  "A neon series: pass, strong. B television: fail, against. C canvas V: pass, none.",
  "D tower level: pass, none. E scanner turn: pass, strong. F shell: fail, against.",
  "G paper: fail, against. H canvas D: pass, none. I universal mask: pass, against.",
  "J non repeating tiles: pass, strong."],
 "Sort A to J into proved, plausible and myth.",
 "Proved A, E, J. Plausible C, D, H. Myth B, F, G, I",
 "Apply the criteria row by row. One row passes the number and still falls.",
 "Strong evidence with a passing number proves A, E and J. C, D and H pass their numbers with no document, so they stay plausible. B, F and G fail their numbers, and I falls because the evidence stands against it despite exact geometry.","options")

# ---------- gate ----------
assert F[200]%100==25
assert round(H,3)==1.618                       # case 93 upper mode
assert abs(2*math.cos(math.radians(36))-H)<1e-12  # case 108 pentagon diagonal/side
assert 7+5==12 and 12+1==13                    # case 116 distinct keys, repeated note
assert [c["n"] for c in CASES]==list(range(61,121)) and len(CASES)==60
assert all(c["part"]==(c["n"]-1)//20+1 for c in CASES)
assert len({c["title"] for c in CASES})==60
BANNED=["fibonacci","phi","golden","add the two previous","sum of the two previous",
        "two previous terms","previous two","—","–","delve","furthermore","moreover",
        "in conclusion","it's important","not only"]
NAMES5=["merz","xenakis","stockhausen","tool","penrose","christensen","modulor",
        "leonardo","icosahedrite","romanesco","shechtman","corbusier"]
for c in CASES:
    assert set(c)=={"n","part","title","intro","data","question","answer","hint","solution","proof","calc"}
    assert c["proof"] in ("enumeration","recomputation","options") and isinstance(c["calc"],bool)
    assert len(c["hint"].split())<=25, (c["n"],len(c["hint"].split()))
    assert len(c["solution"].split())<=90, (c["n"],len(c["solution"].split()))
    text=" ".join([c["title"],c["intro"],*c["data"],c["question"],c["answer"],c["hint"],c["solution"]]).lower()
    for b in BANNED: assert b not in text,(c["n"],b)
    if c["part"]==5:
        for b in NAMES5: assert not re.search(r"\b"+b+r"\b",text),(c["n"],b)
    if c["part"]==6:
        joined=" ".join(c["data"]).lower()
        assert ("tolerance" in joined or "criteria" in joined) and \
               any(w in joined for w in ("document","study","survey","measurements","evidence")),c["n"]
out=Path(__file__).with_name("casos-61-120.json")
out.write_text(json.dumps(CASES,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
print(f"OK {len(CASES)} cases 61-120, parts 4-6, titles unique, secret clean, "
      f"hint max {max(len(c['hint'].split()) for c in CASES)} words, "
      f"solution max {max(len(c['solution'].split()) for c in CASES)} words, "
      f"calc {sum(c['calc'] for c in CASES)}, proofs "
      f"{ {p:sum(c['proof']==p for c in CASES) for p in ('enumeration','recomputation','options')} }")
