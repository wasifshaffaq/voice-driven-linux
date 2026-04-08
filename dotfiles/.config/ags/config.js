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
        ],
    }),
});

App.config({
    windows: [ControlCenter(), AiSidebar()],
    style: './style.css',
});