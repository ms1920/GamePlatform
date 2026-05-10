"""Procedural sound generation - no audio files needed!"""
import pygame
import numpy as np
import math

class SoundEngine:
    """Generate sounds procedurally"""
    
    def __init__(self):
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.sounds = {}
        self.generate_all_sounds()
    
    def generate_tone(self, frequency, duration, volume=0.3):
        """Generate a simple tone"""
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        
        # Generate sine wave
        buf = np.sin(2 * np.pi * frequency * np.linspace(0, duration, n_samples))
        
        # Apply envelope (fade in/out)
        envelope = np.ones(n_samples)
        fade_len = int(0.01 * sample_rate)  # 10ms fade
        envelope[:fade_len] = np.linspace(0, 1, fade_len)
        envelope[-fade_len:] = np.linspace(1, 0, fade_len)
        
        buf = buf * envelope * volume
        
        # Convert to 16-bit
        buf = np.array(buf * 32767, dtype=np.int16)
        
        # Stereo
        buf = np.repeat(buf.reshape(n_samples, 1), 2, axis=1)
        
        sound = pygame.sndarray.make_sound(buf)
        return sound
    
    def generate_beep(self, freq=440, duration=0.1):
        """Generate beep sound"""
        return self.generate_tone(freq, duration, 0.2)
    
    def generate_explosion(self):
        """Generate explosion sound"""
        sample_rate = 22050
        duration = 0.3
        n_samples = int(duration * sample_rate)
        
        # White noise
        buf = np.random.uniform(-1, 1, n_samples)
        
        # Envelope
        envelope = np.exp(-np.linspace(0, 8, n_samples))
        buf = buf * envelope * 0.3
        
        # Convert
        buf = np.array(buf * 32767, dtype=np.int16)
        buf = np.repeat(buf.reshape(n_samples, 1), 2, axis=1)
        
        return pygame.sndarray.make_sound(buf)
    
    def generate_powerup(self):
        """Generate powerup sound"""
        sample_rate = 22050
        duration = 0.3
        n_samples = int(duration * sample_rate)
        
        # Rising frequency
        freqs = np.linspace(200, 800, n_samples)
        t = np.linspace(0, duration, n_samples)
        buf = np.sin(2 * np.pi * freqs * t)
        
        # Envelope
        envelope = np.exp(-np.linspace(0, 3, n_samples))
        buf = buf * envelope * 0.25
        
        # Convert
        buf = np.array(buf * 32767, dtype=np.int16)
        buf = np.repeat(buf.reshape(n_samples, 1), 2, axis=1)
        
        return pygame.sndarray.make_sound(buf)
    
    def generate_hit(self):
        """Generate hit/collision sound"""
        return self.generate_beep(150, 0.05)
    
    def generate_score(self):
        """Generate score sound"""
        sample_rate = 22050
        duration = 0.15
        n_samples = int(duration * sample_rate)
        
        # Chord (C major)
        buf = (np.sin(2 * np.pi * 523 * np.linspace(0, duration, n_samples)) +
               np.sin(2 * np.pi * 659 * np.linspace(0, duration, n_samples)) +
               np.sin(2 * np.pi * 784 * np.linspace(0, duration, n_samples))) / 3
        
        envelope = np.exp(-np.linspace(0, 5, n_samples))
        buf = buf * envelope * 0.2
        
        buf = np.array(buf * 32767, dtype=np.int16)
        buf = np.repeat(buf.reshape(n_samples, 1), 2, axis=1)
        
        return pygame.sndarray.make_sound(buf)
    
    def generate_menu_select(self):
        """Generate menu selection sound"""
        return self.generate_beep(600, 0.08)
    
    def generate_menu_hover(self):
        """Generate menu hover sound"""
        return self.generate_beep(400, 0.05)
    
    def generate_game_over(self):
        """Generate game over sound"""
        sample_rate = 22050
        duration = 0.5
        n_samples = int(duration * sample_rate)
        
        # Falling frequency
        freqs = np.linspace(400, 100, n_samples)
        t = np.linspace(0, duration, n_samples)
        buf = np.sin(2 * np.pi * freqs * t)
        
        envelope = np.ones(n_samples) * 0.2
        buf = buf * envelope
        
        buf = np.array(buf * 32767, dtype=np.int16)
        buf = np.repeat(buf.reshape(n_samples, 1), 2, axis=1)
        
        return pygame.sndarray.make_sound(buf)
    
    def generate_all_sounds(self):
        """Pre-generate all sounds"""
        try:
            self.sounds['beep'] = self.generate_beep()
            self.sounds['explosion'] = self.generate_explosion()
            self.sounds['powerup'] = self.generate_powerup()
            self.sounds['hit'] = self.generate_hit()
            self.sounds['score'] = self.generate_score()
            self.sounds['menu_select'] = self.generate_menu_select()
            self.sounds['menu_hover'] = self.generate_menu_hover()
            self.sounds['game_over'] = self.generate_game_over()
        except Exception as e:
            print(f"Sound generation error: {e}")
            # Fallback to silent sounds
            for key in ['beep', 'explosion', 'powerup', 'hit', 'score', 'menu_select', 'menu_hover', 'game_over']:
                self.sounds[key] = None
    
    def play(self, sound_name):
        """Play a sound"""
        if sound_name in self.sounds and self.sounds[sound_name]:
            try:
                self.sounds[sound_name].play()
            except:
                pass  # Silently fail if sound can't play

# Global sound engine instance
_sound_engine = None

def get_sound_engine():
    """Get or create sound engine"""
    global _sound_engine
    if _sound_engine is None:
        _sound_engine = SoundEngine()
    return _sound_engine

def play_sound(sound_name):
    """Quick play function"""
    get_sound_engine().play(sound_name)
