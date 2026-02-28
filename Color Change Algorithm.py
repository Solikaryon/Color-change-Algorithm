#-*- coding: utf-8 -*-
# Color Change Algorithm - Background Substitution
# @author: Luis Fernando Monjaraz Briseno

import cv2 as cv
import numpy as np
import os

class ColorChangeBackgroundSubstitutor:
    """
    A class to perform real-time color-based background substitution
    using color range detection and image masking.
    """
    
    def __init__(self, background_image_path, color_range_min, color_range_max, exit_key='m'):
        """
        Initialize the background substitutor.
        
        Parameters:
        - background_image_path: Path to the background image file
        - color_range_min: NumPy array [B_min, G_min, R_min] for lower color range
        - color_range_max: NumPy array [B_max, G_max, R_max] for upper color range
        - exit_key: Key to press to exit the program (default: 'm')
        """
        self.background_image_path = background_image_path
        self.color_range_min = color_range_min
        self.color_range_max = color_range_max
        self.exit_key = exit_key
        self.background_image = None
        self.video_capture = None
        
        # Load and validate background image
        if not os.path.exists(background_image_path):
            raise FileNotFoundError(f'Error: Background image "{background_image_path}" not found')
        
        self.background_image = cv.imread(background_image_path)
        if self.background_image is None:
            raise ValueError(f'Error: Failed to load background image "{background_image_path}"')
    
    def initialize_video_capture(self, camera_index=0):
        """
        Initialize video capture from camera.
        
        Parameters:
        - camera_index: Index of the camera device (default: 0 for primary camera)
        """
        self.video_capture = cv.VideoCapture(camera_index)
        
        if not self.video_capture.isOpened():
            raise RuntimeError('Error: Failed to access camera')
        
        # Read first frame to get dimensions
        ret, first_frame = self.video_capture.read()
        if not ret:
            raise RuntimeError('Error: Failed to read first frame from camera')
        
        # Resize background image to match video frame dimensions
        frame_height, frame_width = first_frame.shape[:2]
        self.background_image = cv.resize(
            self.background_image, 
            (frame_width, frame_height)
        )
        
        # Reset video capture to beginning
        self.video_capture.set(cv.CAP_PROP_POS_FRAMES, 0)
        print(f'Video capture initialized: {frame_width}x{frame_height}')
    
    def process_frame(self, frame):
        """
        Process a single frame to substitute the background color.
        
        Parameters:
        - frame: Input BGR image frame
        
        Returns:
        - Processed frame with background substitution
        """
        # Create mask for pixels within the color range
        mask_color_range = cv.inRange(frame, self.color_range_min, self.color_range_max)
        
        # Invert mask (0 where color matches, 255 elsewhere)
        mask_inverted = cv.bitwise_not(mask_color_range)
        
        # Extract foreground (original frame without color range pixels)
        foreground = cv.bitwise_and(frame, frame, mask=mask_inverted)
        
        # Extract background (background image in color range areas)
        background_masked = cv.bitwise_and(
            self.background_image, 
            self.background_image, 
            mask=mask_color_range
        )
        
        # Combine foreground and background
        result = cv.add(foreground, background_masked)
        
        return result
    
    def run(self):
        """
        Main loop for real-time background substitution.
        Press the exit key to stop.
        """
        print(f'Color Change Background Substitutor Started')
        print(f'Color range: MIN={self.color_range_min} MAX={self.color_range_max}')
        print(f'Press "{self.exit_key}" to exit')
        
        try:
            self.initialize_video_capture()
            
            while True:
                # Read frame from video capture
                ret, frame = self.video_capture.read()
                
                if not ret:
                    print('Error: Failed to read frame from camera')
                    break
                
                # Process the frame
                result = self.process_frame(frame)
                
                # Display results
                cv.imshow('Original Frame', frame)
                cv.imshow('Result - Background Substitution', result)
                
                # Check for exit key
                if cv.waitKey(1) & 0xFF == ord(self.exit_key):
                    print(f'Exiting (pressed "{self.exit_key}")')
                    break
        
        except Exception as e:
            print(f'Error during execution: {e}')
        
        finally:
            # Clean up resources
            if self.video_capture is not None:
                self.video_capture.release()
            cv.destroyAllWindows()
            print('Program terminated')


# Main execution
if __name__ == '__main__':
    # Configuration parameters
    background_image_path = 'MH_YianGaruga.jpg'
    
    # Color range in BGR format (for light/white colors)
    # Adjust these values to detect different colors
    color_min = np.array([200, 100, 200])  # Lower bound
    color_max = np.array([255, 255, 255])  # Upper bound
    
    try:
        # Create and run the background substitutor
        substitutor = ColorChangeBackgroundSubstitutor(
            background_image_path=background_image_path,
            color_range_min=color_min,
            color_range_max=color_max,
            exit_key='m'
        )
        
        substitutor.run()
    
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f'Fatal error: {e}')
        exit(1)