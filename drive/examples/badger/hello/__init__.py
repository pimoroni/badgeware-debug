badge.mode(FAST_UPDATE)
screen.font = font.sins
screen.antialias = X4

paper = color.rgb(255, 255, 255)
ink = color.rgb(0, 0, 0)
x = screen.width / 2


def update():
    global x
    if badge.pressed(BUTTON_A):
        x -= 20
    if badge.pressed(BUTTON_C):
        x += 20
    x = clamp(x, 0, screen.width)

    screen.pen = paper
    screen.clear()
    screen.pen = ink
    screen.shape(shape.circle(x, screen.height / 2, 30))
    screen.text("Hello! Press A or C", 10, 10)

    badge.update()
    wait_for_button_or_alarm()


run(update)
