"""Card-by-card comparison. These strings describe the pre-collection audit."""
from .diagnose import ROOT, RULES, CARDS, table
from native.attack_options import EXITS
import json

# One row per written attack. Non-numeric motion language is deliberately
# distinguished from designer thresholds that were never specified.
DIFF={
'Mesh':'F could be scanned when A was unseen. Require a perceived A to distinguish sitting from missing. The trade proxy is unchanged.',
'Orbit':'Closing R used negative field velocity and a second veto on widening. Use actual direction toward R, including for 3 on the keep. The page 2 legal keep fallback remains.',
'Stick':'Static leverage inside C was enough even while widening away from B. Require inward motion toward B. After the strong counter carry, read S instead of repeating the flat.',
'Dagger':'Retreat by 5 alone counted as running with C. Require C also seen moving upfield. Depth 11 is the written dig, not a new distance. Shot bands stay at release.',
'Flood':'No objective numbering, sign or order change. A low jump and retreat are approximated by depth velocity. C depth uses 5 trailing and a safe lane. S can continue to J.',
'Return':'8 closing R and 11 jumping J used depth velocity alone. Test movement toward each named target. R must first keep after a denied give. Only then can 11 divert the return to H.',
'Switch':'Missing 5 counted as following C. Require both follow observations. A confirmed trade now cues the under-carry. The outside read no longer requires an unrelated negative observation about 5.',
'Leak':'10 retreating anywhere counted as following H. Require motion toward H as well. 11 must move toward J to cue H. H belongs in the written first read, not the counter. Existing J pause retained.',
'Divide':'No objective cue change. Static inside leverage and lateral widening stand for the two cues. G is the weak exit. The fold uses perceived R retreat.',
'Wheel':'PC6 imposed an extra F width of 18 m at the handler. Drop this gate. The runner still has his two-leg route. Lead uses the observed path.',
'Wedge':'No objective cue change. Outward 3 and closing 1 trigger the two carries. Safe-lane rejection stands for lost leads. G opens on R control rather than a signalled loss of both leads, for which no cue is defined.',
'Sweep':'9 taking R used negative depth velocity. Use movement toward R. PC6 tested 3 before the keep even though the written counter is a closed lane. Try the keep lane first, then E on a keep.',
'Seam':'Deep list 7,8,11 included wide F and missed C and H. Use marks 5,7,10,11 of the actual four clears. 6 must move toward D for the jump. Read G after the counter carry.',
'Mirror':'Missing H counted as outside leverage by 10. Require H seen for the opposite-side scan. One personal redecision is still the scan approximation.',
'Sail':'No objective cue change. Depth velocity stands for deep versus stepping down. D must pass the same safe-lane test as C and E. S can continue to J.',
'Glance':'9 committing to R used negative depth velocity. Use direction toward R. Absence of 11 no longer implies an outside defender. Give eligibility still requires a legal in-stride pair.',
'Scissors':'Missing 5 could imply both followed C. Require both observations. Otherwise scan F without the extra 8-following-E gate. Apply the 1.5 s late cutoff to the F diagonal only.',
'Screen':'Retreat by 8 ignored E’s first step. Require perceived forward movement by E. Use movement toward F for 8 pressing and 7 cutting off the turn. F still gets the return only after secure control.',
'Power':'Static 4 inside B counted as closing inward. Require inward motion. Test G against R’s lateral position rather than y 50, including the pressured exit.',
'Boot':'3 and 9 being closer to A than R counted as convergence even while moving away. Both must move toward A. Use 4 moving toward B for the drive. The perceived strong step by 2 remains.',
'Channel':'5 inside C could be moving outward. Use inward motion. The race against help and y 69 remain. A stationary mark can still close space, subject to the designer question.',
'Relay':'On B control, 6 moving downfield toward scrimmage counted as jumping D even when moving away from him. Require motion toward D. The first-link order and safe inside reset are unchanged.'
}

def compare():
    quotes=json.loads((ROOT/'reads.json').read_text())
    print('# Written reads and implementation\n')
    print('Owner Field Manual V2.2, attack text only. Both mirrors share the same relative coordinates. '
          'Reads run from top to bottom within each cell. Numeric actions are carry widths toward strength from y 50. '
          'Letters are pass targets. The final brackets list the additional safety exits. '
          'The PC7 column records the translation used where a directional cue has no numeric magnitude in the manual.\n')
    print('In PC6, trail means the defender is at or behind the runner in attack depth. Inside compares absolute widths. '
          'Out requires lateral velocity away from the centre. Deep and closes use positive and negative depth velocity. '
          'Follows compares proximity to two players. PC7 toward uses the sign of the dot product of perceived '
          'defender velocity with displacement to the named target. Inward uses the sign of lateral velocity toward centre. '
          'No magnitude thresholds were fitted. Neither original mark order nor mirror orientation showed a general reversal.\n')
    print('Common change on every card — PC6 added one decision interval to release time when the candidate list was empty. '
          'PC7 compares TTC with release time alone. The late cutoff stays on Mesh, Stick, Mirror and Glance, with Scissors restricted to F. '
          'Other unquantified terms are listed separately. Risk skips, pressure and lateness precede ordinary selection. '
          'The first feasible job competes in PRISM against safety and finish options. An empty read can scan through the quick window. '
          'Scans keep the inherited first label. No legal job means protection.\n')
    rows=[]
    for n,c in CARDS.items():
        first,counter=quotes[str(c.page)]
        def rule(k):
            return '<br>'.join(f'`{expr}` → {b} {a}' for expr,a,b in RULES[k])
        text=rule(n)+f'<br>[{EXITS.get(n,"S")}]'
        if n in ('Flood','Sail'):
            text+='<br>S → '+rule('S')+' [protect]'
        if n=='Screen':
            text+='<br>F → '+rule('F')+' [live turn or S]'
        if n=='Relay':
            text+='<br>B → '+rule('B')+' [0]'
        rows.append((f'{c.page} · {c.form} {n}','“'+first+'”','“'+counter+'”',text,DIFF[n]))
    table('Page and attack/First read/Counter and exit/PC6 order and predicates/Departure and PC7 treatment',rows)
    print("The exact predicate counts, missing tracks and defender distributions are in AUDIT.md.")


if __name__=='__main__':
    compare()
