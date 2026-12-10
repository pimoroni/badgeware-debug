background = color.rgb(0, 0, 0)
sun = color.rgb(255, 160, 0)
x = screen.width / 2


def update():
    global x
    if badge.held(BUTTON_A):
        x -= 0.5
    if badge.held(BUTTON_C):
        x += 0.5
    x = clamp(x, 0, screen.width)

    screen.pen = background
    screen.clear()
    screen.pen = sun
    screen.shape(shape.circle(x, screen.height / 2, 6))


run(update)
