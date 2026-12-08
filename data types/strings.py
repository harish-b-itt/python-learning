# Text
print("Harish")

name = "Rasika"
print(type(name))

print("Her name is",name)

#SLicing

quote = "Hardest choices require strongest will!"
print(quote[:4])
print(quote[1:4])

#string functions
name = name.upper()
print(name)
name = name.lower()
print(name)

note = " " + quote 
print(note.strip())
note = note.strip()
note = note.replace("Hardest", "Hard")
print(note)

triumph_models = "Speed 400, T4, Scrambler 400, Scrambler 400X, Speed Twin 400, Speed Twin 1200, Dayatona 675"

models = triumph_models.split(",")
print(models)

concat_str = "Harish" + "3" + "B"
print(concat_str)

#f - string
lucky_number = 3
text = f"My lucky number is {lucky_number}"
print(text)

price = 109.8402564
txt = f"The price is {price:.2f} dollars"
print(txt)

price = 10
txt = f"The price is {price * 267} dollars"
print(txt)

# Escape characters "\""

txt = "A walrus in a \"bow tie\" taught \rthe trees how \fto waltz."
print(txt)

#String functions

print(quote.center(50))