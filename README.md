# Across · v1

[Русский](README.ru.md)

![Across](assets/skvoz-01-life-map.png)

Across is a skill for AI that helps you think through life decisions, define long-term goals and plan your day deliberately.

It brings together goal-setting techniques studied in behavioural science, planning practices and game mechanics. The skill selects an approach for your situation and helps you put it into practice.

You explore what you want from work, relationships, creativity and rest. You connect those choices to goals, plans and tasks, taking your time, energy and commitments into account.

Different moments call for different kinds of help. With the Sage, you can reflect on what matters. With the Coach, weigh your options. With the Assistant, organise your actions. You can change the kind of help you use and reconsider the goal itself.

With your consent, your stories, decisions and feedback form a personal portrait: what matters to you, where you get stuck and which approaches help. New observations refine it, and useful practices can be saved for future attempts.

A journal and selected notes help you compare what you expected with what happened. That makes cognitive traps easier to spot — for example, when a first impression keeps you from seeing the rest.

When the future feels frightening, Across helps you explore what you can influence and what you can do now. You can examine familiar obstacles, try a different response and gradually reinforce approaches that suit you.

You can also make the process playful: choose an interesting challenge, invent your own reward and notice your progress. Pause and return, change the rules and find enjoyment along the way.

Connect the skill and start with what matters to you now: a wish, a decision or something you want to do.

## How Across works

Start with a question about the future, a plan for today or an account of what happened. Across adapts the conversation to the situation, linking what matters to choices, choices to action, and experience to the next decision. You can revise the goal, workload and type of support as you go.

## Main functions

| Function | How it works | What it helps you do |
|---|---|---|
| Direction and decisions | Builds a picture of the life you want from your own words. Helps identify obstacles, compare trade-offs and decide when to reconsider. | Work out what you want and which choice fits. |
| Goals and planning | Connects your direction to an outcome for the period, week or day. Accounts for energy, time and commitments, and helps you prioritise, defer or replan. | Turn a long-term goal into a manageable plan. |
| Action and obstacles | Helps choose a first step, scale it down when overloaded and plan a response to a recurring obstacle. Recognises partial progress and helps you return after a break. | Start, keep going or recover after a setback. |
| Journal and review | Keeps the original account separate from events, feelings and interpretations. Helps compare expectations with outcomes, spot patterns and adjust the plan. | Find out what helps and what gets in the way. |
| Practices, habits and play | Matches an approach to the situation, such as an if–then plan or a small experiment. You can choose a challenge and reward, track attempts and revise the rules. | Practise an action and see your progress. |
| Conversation modes | The Sage helps you reflect, the Coach helps you weigh options, and the Assistant helps organise actions. Switch modes or continue in free conversation. | Get the right kind of help for the moment. |
| Personal profile and memory | With permission, uses selected records and separates your words and observations from hypotheses. Saves agreed findings or preferences to the folder you choose so you can return to them. | Carry context forward and refine support over time. |
| Connected tools | With a capable client and permission, can work with calendars, reminders, messages, transcripts and search. Markdown works independently of these connections. | Use your own material and move an agreed plan into your existing workflow. |

## Agent prompt

```text
Get the repository files from https://github.com/stephankostyrkin-hue/across and connect the skill only to the current project. Check the file set and hashes against package/MANIFEST.json, copy complete folders, and preserve existing rules and versions. Ask for the project path if you cannot identify it. If setup is blocked, explain the limitation and help in chat using any files you can read.Report separately what was downloaded, what was installed and what is only being used from source. If the skill directory is read-only, use the source for this task and state that activation in future chats is unverified. Keep program execution and global settings outside setup.

Connect package/skvoz-action using the rules in package/START-HERE.md for unpacked files and verify the setup. Read SKILL.md, the shared prompt and the relevant support mode. If I brought a decision, help identify what matters and compare options. If I brought a task or plan, suggest one manageable next step. If I shared an experience, help me reflect on it. If I have no task yet, ask “What matters more right now: working through a choice, planning your day or talking through what happened?” Start without personal memory. If I want continuity across chats, agree on the folder and permission to read, write and share with the model before accessing personal files. Leave external services inactive.
```

## Terms and sources

[Terms of use](package/LICENSE-STATUS.md) · [Third-party notices](package/skvoz-action/references/third-party-notices.md) · [Method sources](package/skvoz-action/references/method-sources.md)
