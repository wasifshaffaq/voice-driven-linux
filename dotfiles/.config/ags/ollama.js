import Widget from 'resource:///com/github/Aylur/ags/widget.js';
import * as Utils from 'resource:///com/github/Aylur/ags/utils.js';

const aiResponse = Widget.Label({
    label: "Hello! I am running locally. How can I help?",
    wrap: true,
    css: 'margin: 10px; color: #cdd6f4; min-height: 200px;',
    vpack: 'start',
});

const aiInput = Widget.Entry({
    placeholder_text: 'Ask Ollama...',
    class_name: 'ai-input',
    css: 'margin: 10px;',
    on_accept: async ({ text }) => {
        if (!text) return;
        aiResponse.label = "Thinking...";
        aiInput.text = ""; 
        
        try {
            const result = await Utils.execAsync([
                'curl', '-X', 'POST', 'http://localhost:11434/api/generate',
                '-d', JSON.stringify({ model: "llama3", prompt: text, stream: false })
            ]);
            const json = JSON.parse(result);
            aiResponse.label = json.response;
        } catch (err) {
            aiResponse.label = "Error connecting to Ollama. Is the service running?";
        }
    },
});

export const AiSidebar = () => Widget.Window({
    name: 'ai-sidebar',
    anchor: ['top', 'right', 'bottom'],
    exclusivity: 'normal',
    keymode: 'on-demand',
    child: Widget.Box({
        vertical: true,
        class_name: 'ai-sidebar',
        css: 'min-width: 350px; padding: 20px;',
        children: [
            Widget.Label({ label: 'Local AI (Ollama)', css: 'font-weight: bold; font-size: 1.3em; margin-bottom: 15px; color: #cba6f7;' }),
            Widget.Scrollable({ vexpand: true, child: aiResponse }),
            aiInput,
        ],
    }),
});