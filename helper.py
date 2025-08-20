from models import *
import cv2
import numpy as np
import mediapipe as mp
import arabic_reshaper
from bidi.algorithm import get_display
from const import *
import os

mp_holistic = mp.solutions.holistic # Holistic model
mp_drawing = mp.solutions.drawing_utils # Drawing utilities

# Create required directories if they don't exist
os.makedirs(os.path.join(DATA_PATH_KEYPOINTS, 'test', '0'), exist_ok=True)
os.makedirs(os.path.join(DATA_PATH, 'test', '0'), exist_ok=True)

def mediapipe_detection(image, model):
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image.flags.writeable = False
    results = model.process(image)
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    return image, results

def draw_landmarks(image, results):
    mp_drawing.draw_landmarks(image, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION) # Draw face connections
    mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS) # Draw pose connections
    mp_drawing.draw_landmarks(image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS) # Draw left hand connections
    mp_drawing.draw_landmarks(image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS) # Draw right hand connections

def draw_styled_landmarks(image, results):
    # Draw face connections

    mp_drawing.draw_landmarks(image, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION, 
                             mp_drawing.DrawingSpec(color=(80,110,10), thickness=1, circle_radius=1), 
                             mp_drawing.DrawingSpec(color=(80,256,121), thickness=1, circle_radius=1)
                             ) 
    # Draw pose connections
    mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
                             mp_drawing.DrawingSpec(color=(80,22,10), thickness=2, circle_radius=4), 
                             mp_drawing.DrawingSpec(color=(80,44,121), thickness=2, circle_radius=2)
                             ) 
    # Draw left hand connections
    mp_drawing.draw_landmarks(image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS, 
                             mp_drawing.DrawingSpec(color=(121,22,76), thickness=2, circle_radius=4), 
                             mp_drawing.DrawingSpec(color=(121,44,250), thickness=2, circle_radius=2)
                             ) 
    # Draw right hand connections  
    mp_drawing.draw_landmarks(image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS, 
                             mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=4), 
                             mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2)
                             ) 
     

def extract_keypoints(results):
    pose = np.array([[res.x, res.y, res.z, res.visibility] for res in results.pose_landmarks.landmark]).flatten() if results.pose_landmarks else np.zeros(33*4)
    face = np.array([[res.x, res.y, res.z] for res in results.face_landmarks.landmark]).flatten() if results.face_landmarks else np.zeros(468*3)
    lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21*3)
    rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21*3)
    return np.concatenate([pose, face, lh, rh])


def detect_chars(image, frame, hands):
    margin = 20
    img_cropped = None
    res = None
    score = 0

    if len(hands) > 0:
        # Get first detected hand regardless of type
        hand = hands[0]
        bbox = hand['bbox']

        # Fix the pt1, pt2 tuple declaration
        pt1 = (bbox[0] - margin, bbox[1] - margin)
        pt2 = (bbox[0] + bbox[2] + margin, bbox[1] + bbox[3] + margin)

        # Crop the image safely
        y1 = max(bbox[1] - margin, 0)
        y2 = min(bbox[1] + bbox[3] + margin, image.shape[0])
        x1 = max(bbox[0] - margin, 0)
        x2 = min(bbox[0] + bbox[2] + margin, image.shape[1])

        img_cropped = image[y1:y2, x1:x2]

        if img_cropped.size > 0:
            img_cropped = process_image(img_cropped)
            cv2.rectangle(frame, pt1, pt2, color=(0, 0, 0), thickness=5)
            preds = model.predict(img_cropped)[0]
            mx = np.argmax(preds)
            score = preds[mx] * 100
            res = classes[mx]

    return res, score, frame




def process_image(img):
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (224,224), interpolation= cv2.INTER_LINEAR)
    img = np.expand_dims(img, 0)
    return img



def detect_words():
    try:
        # Create temporary sequence data using current capture
        test_sequences = []
        window = []
        
        # Load and process the captured frame data
        for frame_num in range(30):  # Repeat for required sequence length
            try:
                res1 = np.load(os.path.join(DATA_PATH_KEYPOINTS, 'test', '0', 'current.npy'))
                lh_rh = res1[1536:]
                # Handle NaN values
                lh_rh = lh_rh[np.logical_not(np.isnan(lh_rh))]
                window.append(lh_rh)
            except Exception as e:
                print(f"Error loading frame data: {e}")
                window.append(np.zeros(84))  # Fallback empty data

        test_sequences.append(window)
        X = np.array(test_sequences)
        
        # Make prediction
        res = model_conv1d.predict(X)
        return actions[np.argmax(res)]
    
    except Exception as e:
        print(f"Error in word detection: {e}")
        return ""

def convert_ara(sequence):
    sequence = ''.join(list(map(lambda x: eng_ara_mapping.get(x,'') , sequence)))
    reshaped_text = arabic_reshaper.reshape(sequence)   
    bidi_text = get_display(reshaped_text) 
    return  bidi_text