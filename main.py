from PIL import Image
from PIL import ImageDraw
from cvzone.HandTrackingModule import HandDetector
import cvzone
import time,copy
from models import *
from helper import *
from const import *
from myutils.insert import insert 
from datetime import datetime
import sys


# global state
session_id = None
user_id = None  # for now, a random user

if len(sys.argv) > 1:
    user_id = sys.argv[1]
    print(f"[INFO] Running for user ID: {user_id}")
else:
    print("[ERROR] No user ID provided.")
    sys.exit(1)
    

detector = HandDetector(staticMode=False, maxHands=2, 
                       detectionCon=0.7, minTrackCon=0.7)  # Lower confidence thresholds

# define a video capture object
vid = cv2.VideoCapture(0)
width  = vid.get(3)   # float `width`
height = vid.get(4)  # float `height`

# Add to global variables
capture_triggered = False
word_capture_triggered = False  # New flag for word mode capture
sequence = [' ']
allpreds = []
threshold = 0.8
n_frames = 0
frames_of_pose = 0
ptime = 0
WORD_MODE = False
Record = False
font = ImageFont.truetype("Arial Unicode.ttf", 40)  # macOS system font

# Global variables for mouse handling
current_buttons = {
    'switch': None,
    'newword': None,
    'backspace': None
}

# Mouse callback function
def mouse_callback(event, x, y, flags, param):
    global session_id
    global user_id
    global WORD_MODE, Record, sequence, frames_of_pose, current_buttons, capture_triggered, word_capture_triggered
    
    if event == cv2.EVENT_LBUTTONDOWN:
        # Capture Button (works in both modes now)

        
        capture_bbox = current_buttons.get('capture')
        if capture_bbox is not None:
            x1, y1, w, h = capture_bbox
            if x1 < x < x1+w and y1 < y < y1+h:
                if WORD_MODE:
                    word_capture_triggered = True
                else:
                    capture_triggered = True

                    
        bbox = current_buttons.get('start_session')
        if bbox and bbox[0] < x < bbox[0]+bbox[2] and bbox[1] < y < bbox[1]+bbox[3]:
            # only create one session
            if session_id is None:
                data = insert("Session", {
                    "userId": user_id,
                    "timestamp": datetime.now()
                    # you can add metadata here
                })
                session_id = data["id"]
                print(f"New session: {session_id}")

        # New Word (only in Word Mode)
        newword_bbox = current_buttons['newword']
        if WORD_MODE and newword_bbox is not None and not Record:
            x1, y1, w, h = newword_bbox
            if x1 < x < x1+w and y1 < y < y1+h:
                Record = True
                frames_of_pose = 0
                if sequence[-1] != ' ':
                    sequence.append(' ')

        # Backspace
        backspace_bbox = current_buttons['backspace']
        if backspace_bbox is not None:
            x1, y1, w, h = backspace_bbox
            if x1 < x < x1+w and y1 < y < y1+h:
                if len(sequence) > 1:
                    sequence.pop()

# Set up mouse callback
cv2.namedWindow('frame')
cv2.setMouseCallback('frame', mouse_callback)


with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.2) as holistic:
    while True:
        # Initialize cursor and length at start of each frame
        cursor = None
        length = 100  # Default safe value
        ret, frame = vid.read()  
        if not ret:
            continue

        # Copy Original Image and detect hands
        img = copy.deepcopy(frame)
        hands_, frame = detector.findHands(frame, flipType=True, draw=True)


        # Update cursor position if hands detected
        if hands_ and n_frames % 5 == 0:
            try:
                # Use first detected hand regardless of type
                lmList = hands_[0]['lmList']
                cursor = lmList[8]
                length, _, _ = detector.findDistance(lmList[8][0:2], lmList[12][0:2], img)
                length = max(0, min(length, 40))
            except (IndexError, KeyError):
                pass

        # Draw UI elements
        frame, _bbox_newword = cvzone.putTextRect(frame, "New Word", [116, 50], 2, 2, 
                                                offset=5, border=5, colorR=(61,33,21), colorB=(17,163,252))
        frame, _bbox_switch = cvzone.putTextRect(frame, "Switch", [412, 50], 2, 2,
                                               offset=5, border=5, colorR=(61,33,21), colorB=(17,163,252))
        frame, _ = cvzone.putTextRect(frame, f'Current Mode: {"WordMode" if WORD_MODE else "CharMode"}', [110, 20], 2, 2,
                                    offset=2, border=0, colorR=(29,29,29), colorB=(29,29,29), colorT=(0,0,255))
        frame, _bbox_backspace = cvzone.putTextRect(frame, "BackSpace", [280, 340], 1, 1,
                                                  offset=5, border=5, colorR=(61,33,21), colorB=(17,163,252))
        
                # In the button drawing section (after other buttons)
        frame, _bbox_capture = cvzone.putTextRect(frame, "Capture", [280, 50], 2, 2, 
                                                offset=5, border=5, colorR=(61,33,21), colorB=(17,163,252))
        
        x, y = int(20), int(height - 50)
        frame, _bbox_start = cvzone.putTextRect(
            frame, "Start Session", (x, y), 2, 2,
            offset=5, border=5, colorR=(61,33,21), colorB=(17,163,252)
        )


        # Update button positions for mouse input
        current_buttons = {
            'switch': _bbox_switch,
            'newword': _bbox_newword,
            'backspace': _bbox_backspace,
            'capture': _bbox_capture,
            'start_session': _bbox_start
        }


        # Handle keyboard input
        key = cv2.waitKey(10) & 0xFF
        if key == ord('s'):
            WORD_MODE = not WORD_MODE
            if sequence[-1] != ' ':
                sequence.append(' ')
        elif key == ord('n') and WORD_MODE and not Record:
            Record = True
            frames_of_pose = 0
            if sequence[-1] != ' ':
                sequence.append(' ')
        elif key == ord('x') and session_id is None:
            data = insert("Session", {
                "userId": user_id,
                "timestamp": datetime.now()
            })
            session_id = data["id"]
            print(f"New session started with ID: {session_id}")
            message = f"New session ID: {session_id}"
            frame, _ = cvzone.putTextRect(
                frame, message, (50, 50), scale=2, thickness=2,
                offset=5, border=5, colorR=(61, 33, 21), colorB=(17, 163, 252)
            )
        elif key == ord('c'):
            if WORD_MODE:
                word_capture_triggered = True
            else:
                capture_triggered = True
        elif key == ord('b') and len(sequence) > 1:
            sequence.pop()
        elif key == ord('q'):
            break

        # Handle hand gestures
        if cursor is not None:
            # Switch mode gesture
            if (_bbox_switch[0] < cursor[0] < _bbox_switch[2] and 
                _bbox_switch[1] < cursor[1] < _bbox_switch[3] and 
                length < 20):
                WORD_MODE = not WORD_MODE
                if sequence[-1] != ' ':
                    sequence.append(' ')

            # Backspace gesture
            if (_bbox_backspace[0] < cursor[0] < _bbox_backspace[2] and 
                _bbox_backspace[1] < cursor[1] < _bbox_backspace[3] and 
                length < 20):
                if len(sequence) > 1:
                    sequence.pop()

        # Handle word mode
        
        if WORD_MODE:
            # Handle manual word capture
            if word_capture_triggered:
                # Save current frame data
                os.makedirs(os.path.join('MP_Data_Videos', 'test', '0'), exist_ok=True)
                os.makedirs(os.path.join(DATA_PATH_KEYPOINTS, 'test', '0'), exist_ok=True)
                
                # Save image
                jpg_path = os.path.join('MP_Data_Videos', 'test', '0', 'current.jpg')
                cv2.imwrite(jpg_path, img)
                
                # Process and save keypoints
                _, results = mediapipe_detection(img, holistic)
                keypoints = extract_keypoints(results)
                npy_path = os.path.join(DATA_PATH_KEYPOINTS, 'test', '0', 'current.npy')
                np.save(npy_path, keypoints)
                
                # Perform detection
                ress = detect_words()
                sequence.append(ress)
                word_capture_triggered = False

                translated = ress  # whatever you append
                if session_id:
                                
                                insert("TranslationLogs", {
                                "sessionId": session_id,
                                "userId": user_id,
                                "text": translated,
                                "timestamp": datetime.now()
                                })
                                print(f"New Translation Inserted: for {session_id} - ${user_id} ")



            # New word gesture with simpler activation
            if cursor is not None and not Record:
                if (_bbox_newword[0] < cursor[0] < _bbox_newword[2] and 
                    _bbox_newword[1] < cursor[1] < _bbox_newword[3] and 
                    length < 15):  # More sensitive distance threshold
                    Record = True
                    frames_of_pose = 0
                    seconds = 1  # Shorter countdown
                    print('Starting recording...')
                    if sequence[-1] != ' ':
                        sequence.append(' ')
            # Record
            if Record:
                # Ensure holistic detection is active
                image, results = mediapipe_detection(img, holistic)
                draw_styled_landmarks(frame, results)

                if frames_of_pose == 30:  # Immediate processing
                    # Save current frame data
                    jpg_path = os.path.join('MP_Data_Videos', 'test', '0', 'current.jpg')
                    cv2.imwrite(jpg_path, img)
                    
                    # Process current frame
                    _, results = mediapipe_detection(img, holistic)
                    keypoints = extract_keypoints(results)
                    npy_path = os.path.join(DATA_PATH_KEYPOINTS, 'test', '0', 'current')
                    np.save(npy_path, keypoints)
                    
                    # Perform detection
                    ress = detect_words()
                    sequence.append(ress)
                    Record = False
                    print("Word captured:", ress)
                
                # Save frames with full body detection
                if 20 < frames_of_pose <= 40:
                    jpg_path = os.path.join('MP_Data_Videos', 'test', '0', f'{frames_of_pose}.jpg')
                    cv2.imwrite(jpg_path, img)
                    
                    # Extract and save keypoints
                    keypoints = extract_keypoints(results)
                    npy_path = os.path.join(DATA_PATH_KEYPOINTS, 'test', '0', str(frames_of_pose))
                    np.save(npy_path, keypoints)

                if frames_of_pose > 40:
                    Record = False
                    ress = detect_words()
                    sequence.append(ress)
                    print("Recording complete")

                # Finish recording
                elif seconds == 0 and frames_of_pose > 90:
                    Record = False
                    ress = detect_words()
                    sequence.append(ress)
                    print("Recording complete")

        # Handle character mode
        else:
            res, score = None, 0
            if n_frames % 2 == 0:
                res, score, frame = detect_chars(image=img, frame=frame, hands=hands_)
                allpreds.append(res)

            if res and len(set(allpreds[-10:])) == 1 and score > threshold:
                if sequence[-1] != res:
                    sequence.append(res)
                    translated = res

                    # Insert only when character has stabilized
                    if session_id:
                        insert("TranslationLogs", {
                            "sessionId": session_id,
                            "userId": user_id,
                            "text": translated,
                            "timestamp": datetime.now()
                        })
                        print(f"Char captured and inserted: {translated} (Session: {session_id})")

            if capture_triggered and not WORD_MODE:
                res, score, _ = detect_chars(image=img, frame=frame, hands=hands_)
                if res and score > threshold:
                    if sequence[-1] != res:
                        sequence.append(res)
                        translated = res

                        # Insert again for manual capture if needed
                        if session_id:
                            insert("TranslationLogs", {
                                "sessionId": session_id,
                                "userId": user_id,
                                "text": translated,
                                "timestamp": datetime.now()
                            })
                            print(f"Manual char insert: {translated} (Session: {session_id})")

                capture_triggered = False  # Reset flag
                

        # Draw text overlay
        img_pil = Image.fromarray(frame)
        draw = ImageDraw.Draw(img_pil)
        bidi_text = convert_ara(sequence)
        draw.text((250, 400), bidi_text, (255,255,255), font=font, align='center')
        frame = np.array(img_pil)

        # Update counters and display
        n_frames += 1
        frames_of_pose += 1
        
        # FPS calculation
        ctime = time.time()
        fps = 1/(ctime - ptime)
        cv2.putText(frame, f'FPS: {int(fps)}', (0,12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)
        ptime = ctime

        cv2.imshow("frame", frame)


    vid.release()
    cv2.destroyAllWindows()
