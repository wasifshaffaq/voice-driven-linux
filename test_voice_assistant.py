import unittest
from unittest.mock import patch, MagicMock
import os
import sys
import re
import importlib.util

# Mock dependencies before importing voice_assistant
sys.modules['speech_recognition'] = MagicMock()
sys.modules['pyttsx3'] = MagicMock()

# Load voice_assistant module directly from path
module_path = os.path.abspath(os.path.join(
    os.path.dirname(__file__), 
    'dotfiles', '.config', 'voice-assistant', 'voice_assistant.py'
))
spec = importlib.util.spec_from_file_location("voice_assistant", module_path)
va = importlib.util.module_from_spec(spec)
sys.modules["voice_assistant"] = va
spec.loader.exec_module(va)

class TestVoiceAssistant(unittest.TestCase):

    def setUp(self):
        # Override the commands list with the official commands.json contents for testing
        self.test_commands = [
            {
                "pattern": "^(open|launch|start) terminal$",
                "command": "hyprctl dispatch exec kitty",
                "response": "Opening terminal"
            },
            {
                "pattern": "^(close|kill) (window|active)$",
                "command": "hyprctl dispatch killactive",
                "response": "Closing window"
            },
            {
                "pattern": "^(open|launch|show) menu$",
                "command": "rofi -show drun",
                "response": "Opening launcher"
            },
            {
                "pattern": "^toggle (bar|waybar)$",
                "command": "~/.config/waybar/scripts/toggle_waybar.sh",
                "response": "Toggling bar"
            },
            {
                "pattern": "^volume up|increase volume$",
                "command": "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+",
                "response": "Volume increased"
            },
            {
                "pattern": "^volume down|decrease volume$",
                "command": "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-",
                "response": "Volume decreased"
            },
            {
                "pattern": "^(mute|unmute) audio|toggle mute$",
                "command": "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle",
                "response": "Toggling mute"
            },
            {
                "pattern": "^(run )?cleanup|system clean|maintenance$",
                "command": "~/.config/voice-assistant/scripts/maintenance.sh",
                "response": "Starting system maintenance"
            },
            {
                "pattern": "^system update|update packages$",
                "command": "kitty --hold -e paru -Syu",
                "response": "Starting system update"
            }
        ]
        va.load_commands = MagicMock(return_value=self.test_commands)

    @patch('voice_assistant.speak')
    @patch('voice_assistant.execute_command')
    @patch('voice_assistant.play_sound')
    def test_open_terminal(self, mock_play, mock_exec, mock_speak):
        va.process_text("open terminal")
        mock_speak.assert_called_with("Opening terminal")
        mock_exec.assert_called_with("hyprctl dispatch exec kitty")
        mock_play.assert_any_call("success")

    @patch('voice_assistant.speak')
    @patch('voice_assistant.execute_command')
    @patch('voice_assistant.play_sound')
    def test_close_window(self, mock_play, mock_exec, mock_speak):
        va.process_text("kill active")
        mock_speak.assert_called_with("Closing window")
        mock_exec.assert_called_with("hyprctl dispatch killactive")
        
        va.process_text("close window")
        mock_speak.assert_called_with("Closing window")
        mock_exec.assert_called_with("hyprctl dispatch killactive")

    @patch('voice_assistant.speak')
    @patch('voice_assistant.execute_command')
    @patch('voice_assistant.play_sound')
    def test_volume_adjustments(self, mock_play, mock_exec, mock_speak):
        va.process_text("volume up")
        mock_exec.assert_any_call("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+")
        
        va.process_text("decrease volume")
        mock_exec.assert_any_call("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-")

    @patch('voice_assistant.speak')
    @patch('voice_assistant.execute_command')
    @patch('voice_assistant.play_sound')
    def test_waybar_toggle(self, mock_play, mock_exec, mock_speak):
        va.process_text("toggle waybar")
        mock_exec.assert_called_with("~/.config/waybar/scripts/toggle_waybar.sh")

    @patch('voice_assistant.speak')
    @patch('voice_assistant.execute_command')
    @patch('voice_assistant.play_sound')
    def test_unrecognized_command(self, mock_play, mock_exec, mock_speak):
        va.process_text("launch spaceship")
        mock_speak.assert_called_with("Command not recognized.")
        mock_exec.assert_not_called()
        mock_play.assert_any_call("error")

    @patch('voice_assistant.speak')
    @patch('voice_assistant.ask_ollama')
    def test_ask_ollama_integration(self, mock_ollama, mock_speak):
        mock_ollama.return_value = "The sky is blue."
        
        va.process_text("ask ai why is the sky blue")
        mock_ollama.assert_called_with("why is the sky blue")
        mock_speak.assert_called_with("The sky is blue.")

        va.process_text("ask ollama what is a web socket")
        mock_ollama.assert_called_with("what is a web socket")

if __name__ == '__main__':
    unittest.main()
