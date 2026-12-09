import turtle

screen = turtle.Screen()
screen.title("График функции y = x^2")
screen.setworldcoordinates(-5, -5, 5, 25)

pen = turtle.Turtle()
pen.speed(0)
pen.pensize(2)

# Оси координат
pen.penup()
pen.goto(-5, 0)
pen.pendown()
pen.goto(5, 0)

pen.penup()
pen.goto(0, -5)
pen.pendown()
pen.goto(0, 25)

# График функции
pen.color("red")
pen.penup()

for i in range(-500, 501):
    x = i / 100
    y = x ** 2

    if i == -500:
        pen.goto(x, y)
        pen.pendown()
    else:
        pen.goto(x, y)

turtle.done()
