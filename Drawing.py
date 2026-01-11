import mediapipe, cv2 as cv, os, numpy, math

# TODO: ADD AN OPTION TO SAVE THE ANNOTATIONS.

# IMAGES MANIPULATION VARIABLES AND INITIALIZATIONS
cam = cv.VideoCapture(0)
cam.set(3, 1280)
cam.set(4, 720)
canvas = numpy.zeros([720, 1280, 3], numpy.uint8)
px, py = 0, 0

# MEDIAPIPE1
mphand = mediapipe.solutions.hands
hands = mphand.Hands(min_detection_confidence=0.8)
drawUtils = mediapipe.solutions.drawing_utils

# HEADER PHOTO INITIALIZATION
PATH = "Photos"
images = [x for x in os.listdir(PATH)]
num = 1

# DEFINING COLOURS
red = (0, 0, 255)
purple = (152, 3, 255)[::-1]
hot_pink = (255, 105, 180)[::-1]
dblue = (4, 30, 66)[::-1]
mint = (175, 234, 220)[::-1]
blue_green = (13, 200, 200)[::-1]
yellow = (255, 255, 0)[::-1]
black = (0, 0, 0)

# PAINTING INITIALIZATIONS
brush_size = 10
eraser_size = 100
current_colour = hot_pink
current_brush = "brush"

finger_list = [4, 8, 12, 16, 20]


# FUNTIONS
def left_or_not(mark_list):
    if mark_list[4][1] < mark_list[20][1]:
        return False
    elif mark_list[4][1] > mark_list[20][1]:
        return True


def resize_brush(current_brush_type):
    global brush_size
    global eraser_size
    if len(handlmList) != 0:
        thumbx, thumby = handlmList[4][1], handlmList[4][2]

        # DRAWING CIRCLES ON THE FINGERS
        cv.circle(img, (x1, y1), 15, blue_green, -1)
        cv.circle(img, (thumbx, thumby), 15, blue_green, -1)

        # CENTER OF THE LINE
        cx = (x1 + thumbx) // 2
        cy = (y1 + thumby) // 2

        # DRAWING THE LINE
        cv.line(img, (x1, y1), (thumbx, thumby), blue_green, 5)

    # CALCULATING THE DISTANCE
    length = math.hypot(x1 - thumbx, y1 - thumby)
    if current_brush_type == "brush":
        brush_size = int(numpy.interp(length, [50, 300], [5, 50]))

        # DRAWING CIRCLE IN THE MIDDLE OF THE LINE
        cv.circle(img, (cx, cy), brush_size, blue_green, -1)

    elif current_brush_type == "eraser":
        eraser_size = int(numpy.interp(length, [50, 300], [5, 100]))

        # DRAWING CIRCLE IN THE MIDDLE OF THE LINE
        cv.circle(img, (cx, cy), eraser_size, blue_green, -1)


def number_of_finger_up(HandLandMarkList):
    up_or_not = []

    # CONDITION TO CHECK IF HAND IS LEFT OR RIGHT AND ADJUST THE SAME FOR THE THUMB
    if left_or_not(HandLandMarkList):
        if HandLandMarkList[4][1] > HandLandMarkList[3][1]:
            up_or_not.append(1)
        else:
            up_or_not.append(0)
    else:
        if HandLandMarkList[4][1] < HandLandMarkList[3][1]:
            up_or_not.append(1)
        else:
            up_or_not.append(0)

    # LOOP TO CHECK FOR INDEX, MIDDLE, RING AND PINKY FINGERS
    for id in range(1, 5):
        if HandLandMarkList[finger_list[id]][2] < HandLandMarkList[finger_list[id] - 2][2]:
            up_or_not.append(1)
        else:
            up_or_not.append(0)
    return up_or_not, up_or_not.count(1)


def show_image(image):
    header = cv.imread(f"{PATH}/{images[image]}")
    y, x, _ = header.shape
    img[0:y, 0:x] = header
    canvas[0:y, 0:x] = header


while True:
    # READING CAM
    _, img = cam.read()
    img = cv.flip(img, 2)
    frames = cv.cvtColor(img, cv.COLOR_BGR2RGB)

    h, w, c = frames.shape

    # MEDIAPIPE THING
    results = hands.process(frames)
    handlmList = []
    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        for id, LandMark in enumerate(hand.landmark):
            handlmList.append([id, int(LandMark.x * w), int(LandMark.y * h)])

        drawUtils.draw_landmarks(img, hand, mphand.HAND_CONNECTIONS)

        if handlmList:

            x1, y1 = handlmList[finger_list[1]][1], handlmList[finger_list[1]][2]
            x2, y2 = handlmList[finger_list[2]][1], handlmList[finger_list[2]][2]

            if px and py == 0:
                px, py = x1, y1

            # SELECTION MODE
            # CHECKING FOR FINGERS:    INDEX               |            MIDDLE
            if number_of_finger_up(handlmList)[0][1] == 1 and number_of_finger_up(handlmList)[0][2] == 1:
                cv.rectangle(img, (x1 - 5, y1 - 25), (x2 + 5, y2 + 25), current_colour, cv.FILLED)
                cv.putText(img, "SELECTION MODE", (0, 150), cv.FONT_HERSHEY_SIMPLEX, 2, current_colour, 2)

                # FOR RED
                if 0 < y1 < 100 and 310 < x1 < 450:
                    current_colour = red
                    num = 0
                    current_brush = "brush"

                # FOR BLUE
                elif 0 < y1 < 100 and 580 < x1 < 690:
                    current_colour = mint
                    num = 1
                    current_brush = "brush"

                # FOR YELLOW
                elif 0 < y1 < 100 and 830 < x1 < 930:
                    current_colour = yellow
                    num = 2
                    current_brush = "brush"

                # FOR ERASER
                elif 0 < y1 < 100 and 1080 < x1 < 1200:
                    current_colour = black
                    num = 3
                    current_brush = "eraser"

                # FOR RESIZING THE BRUSH
                elif 0 < y1 < 100 and 0 < x1 < 200:
                # elif 0 < y1 < 100:
                    resize_brush(current_brush)


            # DRAWING MODE
            elif number_of_finger_up(handlmList)[0][1] == 1:
                if current_colour == black:
                    cv.line(img, (px, py), (x1, y1), current_colour, eraser_size)
                    cv.line(canvas, (px, py), (x1, y1), current_colour, eraser_size)
                elif current_colour != black:
                    cv.line(img, (px, py), (x1, y1), current_colour, brush_size)
                    cv.line(canvas, (px, py), (x1, y1), current_colour, brush_size)

            px, py = x1, y1
    show_image(num)

    # DISPLAYING CAM
    # cv.imshow("Canvas", canvas)
    # cv.imshow("Camera", img)

    # cv.imshow("Mix", cv.addWeighted(canvas, 0.3, img, 0.7, 0))
    # cv.imshow("Mix", cv.addWeighted(canvas, 1, img, 1,  0))

    # cv.imshow("Added", cv.add(img, canvas))



    # FROM OPENCV SITE IDK WHAT THE HECK IS GOING ON HERE

    # I want to put logo on top-left corner, So I create a ROI
    rows, cols, channels = canvas.shape
    roi = img[0:rows, 0:cols]

    # Now create a mask of logo and create its inverse mask also
    img2gray = cv.cvtColor(canvas, cv.COLOR_BGR2GRAY)
    ret, mask = cv.threshold(img2gray, 10, 255, cv.THRESH_BINARY)
    mask_inv = cv.bitwise_not(mask)

    # Now black-out the area of logo in ROI
    img1_bg = cv.bitwise_and(roi, roi, mask=mask_inv)

    # Take only region of logo from logo image.
    img2_fg = cv.bitwise_and(canvas, canvas, mask=mask)

    # Put logo in ROI and modify the main image
    dst = cv.add(img1_bg, img2_fg)
    img[0:rows, 0:cols] = dst

    cv.imshow("Air Canvas", img)

    if cv.waitKey(1) & 0xFF == ord(" "):
        break
cam.release()
cv.destroyAllWindows()
