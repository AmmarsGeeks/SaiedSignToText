from PIL import Image, ImageDraw
import cv2
import cvzone
import time
import copy
import mediapipe as mp
from helper import convert_ara
from cvzone.HandTrackingModule import HandDetector
from const import *

# Initialize models
mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils

class SignLanguageSimulator:
    def __init__(self):
        self.vid = cv2.VideoCapture(0)
        self.sequence = []
        self.font = ImageFont.truetype("Arial Unicode.ttf", 40)
        self.holistic = mp_holistic.Holistic(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.2
        )
        self.detector = HandDetector(maxHands=2, detectionCon=0.7)
        self.current_hands = []

    def process_frame(self):
        ret, frame = self.vid.read()
        if not ret:
            return None

        # Detect hands
        hands, _ = self.detector.findHands(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        self.current_hands = [h['type'] for h in hands] if hands else []

        # Holistic processing
        results = self.holistic.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        
        # Draw landmarks
        self.draw_landmarks(frame, results)
        
        # Prepare display
        frame = self.add_ui_overlays(frame)
        return frame

    def draw_landmarks(self, frame, results):
        # Draw face landmarks
        mp_drawing.draw_landmarks(
            frame, 
            results.face_landmarks, 
            mp_holistic.FACEMESH_TESSELATION,
            mp_drawing.DrawingSpec(color=(80, 110, 10), thickness=1, circle_radius=1),
            mp_drawing.DrawingSpec(color=(80, 256, 121), thickness=1, circle_radius=1)
        )

        
        # Draw pose landmarks
        mp_drawing.draw_landmarks(
            frame, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(80, 22, 10)),
            mp_drawing.DrawingSpec(color=(80, 44, 121)))

    def add_ui_overlays(self, frame):
        img_pil = Image.fromarray(frame)
        draw = ImageDraw.Draw(img_pil)
        
        # Display mode
        draw.text((20, 20), "وضع الكلمات", (255,255,255), font=self.font)
        
        # Display hands
        hand_text = " | ".join(self.current_hands)
        draw.text((frame.shape[1]-200, 20), hand_text, (255,255,255), font=self.font)
        
        # Display Arabic text
        bidi_text = convert_ara(self.sequence)
        draw.text((50, frame.shape[0]-100), bidi_text, (255,255,255), font=self.font, align='right')
        
        return np.array(img_pil)

    def run(self):
        TEXT_PHRASES = {
            '1': "السلام",
            '2': "عليكم",
            '3': "معكم",
            '4': "عمار",
            '5': "حموش",
            '6': "وانا",
            '7': "هنا",
            '8': "لاقدم",
            '9': "لكم",
            '0': "مشروع"
        }

        while True:
            frame = self.process_frame()
            if frame is None:
                continue

            cv2.imshow('Simulator', frame)
            
            key = cv2.waitKey(10) & 0xFF
            if key == ord('q'):
                break
                
            if chr(key) in TEXT_PHRASES:
                self.sequence.append(TEXT_PHRASES[chr(key)])

        self.vid.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    simulator = SignLanguageSimulator()
    simulator.run()