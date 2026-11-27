from production import AND, OR, NOT, PASS, FAIL, IF, THEN, match, populate, simplify, variables
from data import *

# PROBLEM 4:
def transitive_rule():
    rule = IF( AND('(?x) beats (?y)', '(?y) beats (?z)'), THEN('(?x) beats (?z)') )
    return rule

# PROBLEM 5:
def family_rules():
    rules = [ 
        IF( 'person (?x)',
            THEN('self (?x) (?x)') ),

        IF( AND('parent (?p) (?x)',
                'parent (?p) (?y)',
                NOT('self (?x) (?y)')),
            THEN('sibling (?x) (?y)') ),

        IF( 'parent (?y) (?x)',
            THEN('child (?x) (?y)') ),

        IF( AND('parent (?p) (?x)',
                'parent (?q) (?y)',
                'sibling (?p) (?q)',
                NOT('self (?p) (?q)')),
            THEN('cousin (?x) (?y)')),

        IF( AND('parent (?x) (?p)',
                'parent (?p) (?y)'),
            THEN('grandparent (?x) (?y)')),
        
        IF( 'grandparent (?y) (?x)',
            THEN('grandchild (?x) (?y)') )
            ]
    return rules

# PROBLEM 6:
def backchain_to_goal_tree(rules, hypothesis):
    goal_tree = [hypothesis]

    for rule in rules:
        bindings = match(rule.consequent(), hypothesis)

        if bindings is not None:
            antecedent = populate(rule.antecedent(), bindings)
            if isinstance(antecedent, str):
                subtree = backchain_to_goal_tree(rules, antecedent)
            else:
                subtree = antecedent.__class__(
                    [backchain_to_goal_tree(rules, leaf) for leaf in antecedent]
                )
            goal_tree.append(subtree)
    return simplify(OR(goal_tree))
