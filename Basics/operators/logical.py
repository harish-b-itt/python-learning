# priority of the operators

result = not True and False
# Step 1: (not True) -> False
# Step 2: False and False -> False

result = True or False and False
# Step 1: (False and False) -> False
# Step 2: True or False -> True

x = 10
y = 5
result = not x == 10 or y > 2
# Step 1 (Comparisons): (x == 10) is True; (y > 2) is True
# Step 2 (NOT): not True -> False
# Step 3 (OR): False or True -> True
