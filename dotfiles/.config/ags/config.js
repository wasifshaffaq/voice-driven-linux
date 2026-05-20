import App from 'resource:///com/github/Aylur/ags/app.js';
import Widget from 'resource:///com/github/Aylur/ags/widget.js';
import Audio from 'resource:///com/github/Aylur/ags/service/audio.js';
import Battery from 'resource:///com/github/Aylur/ags/service/battery.js';
import { AiSidebar } from './ollama.js';

const VolumeSlider = () => Widget.Box({
    class_name: 'volume',
    css: 'min-width: 180px; margin: 10px;',
    children: [
        Widget.Icon().hook(Audio, icon => {
            if (!Audio.speaker) return;
            icon.icon = Audio.speaker.is_muted ? 'audio-volume-muted-symbolic' : 'audio-volume-high-symbolic';
        }, 'speaker-changed'),
        Widget.Slider({
            hexpand: true,
            draw_value: false,
            on_change: ({ value }) => Audio.speaker.volume = value,
            setup: slider => slider.hook(Audio, () => {
                slider.value = Audio.speaker?.volume || 0;
            }, 'speaker-changed'),
        }),
    ],
});

const BatteryLabel = () => Widget.Label({
    class_name: 'battery',
    css: 'margin: 10px; font-weight: bold;',
    label: Battery.bind('percent').transform(p => `Battery: ${p}%`),
});

const VoiceAssistant = () => {
    const statusLabel = Widget.Label({
        label: 'Checking...',
        class_name: 'voice-status',
        css: 'margin-left: 5px; color: #a6adc8;',
    });

    const triggerButton = Widget.Button({
        class_name: 'voice-trigger-btn',
        on_clicked: () => {
            App.closeWindow('control-center');
            Widget.Label({ label: 'Listening...' }); // visual state
            Utils.execAsync([
                'bash', '-c', 
                '~/.config/voice-assistant/venv/bin/python ~/.config/voice-assistant/voice_assistant.py --trigger'
            ]).catch(print);
        },
        child: Widget.Box({
            children: [
                Widget.Icon({ icon: 'audio-input-microphone-symbolic', css: 'margin-right: 5px; color: #f5c2e7;' }),
                Widget.Label('Speak Command'),
            ]
        })
    });

    const box = Widget.Box({
        vertical: true,
        css: 'margin-top: 15px; padding: 10px; border-top: 1px solid #585b70;',
        children: [
            Widget.Box({
                children: [
                    Widget.Label({ label: 'Voice Automation:', css: 'font-weight: bold; color: #f5c2e7;' }),
                    statusLabel
                ]
            }),
            Widget.Box({
                css: 'margin-top: 8px;',
                children: [triggerButton]
            })
        ]
    });

    // Check status every 5 seconds
    Utils.interval(5000, () => {
        Utils.execAsync(['systemctl', '--user', 'is-active', 'voice-assistant.service'])
            .then(out => {
                if (out.trim() === 'active') {
                    statusLabel.label = 'Active';
                    statusLabel.css = 'margin-left: 5px; color: #a6e3a1;';
                } else {
                    statusLabel.label = 'Inactive';
                    statusLabel.css = 'margin-left: 5px; color: #f38ba8;';
                }
            })
            .catch(() => {
                statusLabel.label = 'Inactive';
                statusLabel.css = 'margin-left: 5px; color: #f38ba8;';
            });
    }, box);

    return box;
};

const ControlCenter = () => Widget.Window({
    name: 'control-center',
    class_name: 'control-center-window',
    anchor: ['top', 'right'],
    margins: [10, 10],
    exclusivity: 'normal',
    child: Widget.Box({
        vertical: true,
        css: 'padding: 20px; background-color: rgba(30,30,46,0.9); border-radius: 10px; border: 2px solid #89b4fa; color: white;',
        children: [
            Widget.Label({ label: 'Control Center', css: 'font-size: 1.2em; margin-bottom: 10px;' }),
            VolumeSlider(),
            BatteryLabel(),
            VoiceAssistant(),
        ],
    }),
});

App.config({
    windows: [ControlCenter(), AiSidebar()],
    style: './style.css',
});