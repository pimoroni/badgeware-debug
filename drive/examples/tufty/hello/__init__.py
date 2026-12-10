badge.mode(HIRES)
screen.font = font.sins
screen.antialias = X4

background = color.rgb(20, 20, 40)
ink = color.rgb(255, 255, 255)
sun = color.rgb(255, 200, 0)
x = screen.width / 2


def update():
    global x
    if badge.held(BUTTON_A):
        x -= 2
    if badge.held(BUTTON_C):
        x += 2
    x = clamp(x, 0, screen.width)

    screen.pen = background
    screen.clear()
    screen.pen = sun
    screen.shape(shape.circle(x, screen.height / 2, 30))
    screen.pen = ink
    screen.text("Hello! Hold A or C", 10, 10)


run(update)
