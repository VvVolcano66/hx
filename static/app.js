const scenes = [
  {
    id: "refuse",
    tag: "边界练习",
    title: "拒绝临时求助",
    prompt: "朋友：你现在能不能帮我做个东西？今晚就要。",
    description: "朋友临时让你帮忙，但你今天真的很累。你想不伤关系，也不把自己硬塞进崩溃边缘。",
    skill: "不讨好也能礼貌",
    options: [
      {
        text: "行吧。",
        feedback: "你答应了，但没有照顾自己的状态。短期避免尴尬，后面可能更累。",
        level: "习惯性配合",
        stress: -5,
        overthink: 15,
        courage: 0,
      },
      {
        text: "我今天有点累，可能帮不了你。你可以先把最急的部分发我，我明天看看能不能给一点建议。",
        feedback: "你选择了清楚表达边界，同时给出一个可承受的小出口。",
        level: "温和但清楚",
        stress: -20,
        overthink: -30,
        courage: 18,
      },
      {
        text: "不回消息。",
        feedback: "沉默能暂时躲开压力，但容易让内心反复排练对方的反应。",
        level: "回避待机中",
        stress: 5,
        overthink: 25,
        courage: -5,
      },
    ],
  },
  {
    id: "teacher",
    tag: "提问练习",
    title: "向老师开口提问",
    prompt: "老师刚讲完一道题，全班安静，你其实没听懂第二步。",
    description: "你想提问，但担心大家觉得你基础差。练习目标是把问题说具体，而不是把自己评价一遍。",
    skill: "把问题说小一点",
    options: [
      {
        text: "老师，我第二步为什么能这样变形没跟上，可以再讲一下这个地方吗？",
        feedback: "问题具体、礼貌，也没有攻击自己。别人更容易知道该怎么帮你。",
        level: "具体提问",
        stress: -16,
        overthink: -24,
        courage: 20,
      },
      {
        text: "老师我是不是太笨了，这个完全不懂。",
        feedback: "你表达了困难，但把焦点放到了自我否定上，问题本身反而模糊了。",
        level: "自责式求助",
        stress: 8,
        overthink: 12,
        courage: 4,
      },
      {
        text: "算了，下课再自己搜。",
        feedback: "自己查当然可以，但如果每次都吞回去，提问这块肌肉就没机会长出来。",
        level: "安静撤退",
        stress: 4,
        overthink: 18,
        courage: -4,
      },
    ],
  },
  {
    id: "group",
    tag: "破冰练习",
    title: "在群里发第一句话",
    prompt: "新小组群已经建好 10 分钟了，没人说话。",
    description: "你不想做最尴尬的那个人，但项目要开始推进。练习目标是发出低压力、可回应的第一句。",
    skill: "给沉默开一扇门",
    options: [
      {
        text: "大家好，我是林一。我今晚 8 点后有空，要不要先把分工简单列一下？",
        feedback: "你提供了身份、时间和一个具体动作，别人接话的成本变低了。",
        level: "自然破冰",
        stress: -18,
        overthink: -20,
        courage: 18,
      },
      {
        text: "有人在吗？",
        feedback: "能开头，但信息量太少。对方可能不知道接下来要聊什么。",
        level: "轻微试探",
        stress: -4,
        overthink: 4,
        courage: 6,
      },
      {
        text: "一直看着输入框，删掉三次。",
        feedback: "这很真实，但练习室建议你先发一个小而具体的版本，不需要完美。",
        level: "输入框循环",
        stress: 8,
        overthink: 22,
        courage: -6,
      },
    ],
  },
  {
    id: "disagree",
    tag: "观点练习",
    title: "表达不同意见",
    prompt: "小组准备采用一个方案，但你发现它可能赶不上截止时间。",
    description: "你担心反对会显得扫兴。练习目标是先承认对方的价值，再提出可讨论的风险。",
    skill: "不同意也不等于敌对",
    options: [
      {
        text: "这个方向我觉得有亮点，但时间可能不够。要不要保留核心部分，把展示做轻一点？",
        feedback: "你没有否定人，而是在讨论方案风险，并给了替代路径。",
        level: "建设性不同意",
        stress: -17,
        overthink: -22,
        courage: 19,
      },
      {
        text: "这个不行。",
        feedback: "表达很清楚，但缺少理由和替代方案，容易让讨论卡住。",
        level: "直接但生硬",
        stress: 6,
        overthink: 8,
        courage: 10,
      },
      {
        text: "先不说，反正大家都同意了。",
        feedback: "你保住了表面平静，但风险还在，内耗可能会接手后半场。",
        level: "吞回意见",
        stress: 6,
        overthink: 24,
        courage: -4,
      },
    ],
  },
];

const state = {
  mode: "start",
  activeScene: scenes[0],
  aiScene: null,
  stress: 60,
  overthink: 65,
  courage: 35,
  history: [],
};

const clamp = (value) => Math.max(0, Math.min(100, value));
const $ = (selector) => document.querySelector(selector);

const startScreen = $("#startScreen");
const practiceShell = $("#practiceShell");
const reportPanel = $("#reportPanel");
const fixedSection = $("#fixedSection");
const aiSection = $("#aiSection");
const sceneList = $("#sceneList");
const promptText = $("#promptText");
const sceneTag = $("#sceneTag");
const sceneTitle = $("#sceneTitle");
const sceneDescription = $("#sceneDescription");
const options = $("#options");
const feedbackBox = $("#feedbackBox");
const historyList = $("#historyList");
const reportScore = $("#reportScore");
const generateBtn = $("#generateBtn");
const scoreBtn = $("#scoreBtn");
const topicSelect = $("#topicSelect");
const answerInput = $("#answerInput");
const aiQuestion = $("#aiQuestion");
const aiStatus = $("#aiStatus");
const scoreHint = $("#scoreHint");

const meters = {
  stress: [$("#stressValue"), $("#stressBar")],
  overthink: [$("#overthinkValue"), $("#overthinkBar")],
  courage: [$("#courageValue"), $("#courageBar")],
};

function showMode(mode) {
  state.mode = mode;
  startScreen.classList.toggle("hidden", mode !== "start");
  practiceShell.classList.toggle("hidden", mode === "start");
  reportPanel.classList.toggle("hidden", mode === "start");
  fixedSection.classList.toggle("hidden", mode !== "fixed");
  aiSection.classList.toggle("hidden", mode !== "ai");
  $("#modeTitle").textContent = mode === "ai" ? "AI 生成问题" : "固定问题";
  render();
}

function renderScenes() {
  sceneList.innerHTML = "";
  scenes.forEach((scene) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `scene-tab${scene.id === state.activeScene.id ? " active" : ""}`;
    button.textContent = scene.title;
    button.addEventListener("click", () => {
      state.activeScene = scene;
      renderStage();
      renderScenes();
    });
    sceneList.appendChild(button);
  });
}

function renderMeters() {
  Object.entries(meters).forEach(([key, [valueNode, barNode]]) => {
    valueNode.textContent = state[key];
    barNode.style.width = `${state[key]}%`;
  });
}

function renderStage() {
  const scene = state.activeScene;
  promptText.textContent = scene.prompt;
  sceneTag.textContent = scene.tag;
  sceneTitle.textContent = scene.title;
  sceneDescription.textContent = scene.description;
  options.innerHTML = "";

  scene.options.forEach((option, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "option-button";
    button.textContent = `${String.fromCharCode(65 + index)}. ${option.text}`;
    button.addEventListener("click", () => chooseOption(scene, option));
    options.appendChild(button);
  });
}

function chooseOption(scene, option) {
  state.stress = clamp(state.stress + option.stress);
  state.overthink = clamp(state.overthink + option.overthink);
  state.courage = clamp(state.courage + option.courage);
  addHistory({
    scene: scene.title,
    level: option.level,
    skill: scene.skill,
    feedback: option.feedback,
    score: null,
    stress: option.stress,
    overthink: option.overthink,
    courage: option.courage,
  });
}

function signed(value) {
  return value > 0 ? `+${value}` : `${value}`;
}

function addHistory(item) {
  state.history.unshift(item);
  state.history = state.history.slice(0, 8);
  renderReport();
  renderMeters();
}

function renderReport() {
  const latest = state.history[0];
  if (!latest) return;

  $("#reportPractice").textContent = latest.scene;
  $("#reportLevel").textContent = latest.level;
  $("#reportSkill").textContent = latest.skill;
  reportScore.textContent = latest.score ? `${latest.score} 分` : "选择题练习";
  feedbackBox.innerHTML = `
    <strong>${latest.level}</strong>
    <p>${latest.feedback}</p>
    <p>社交压力 ${signed(latest.stress)}，内耗 ${signed(latest.overthink)}，勇气值 ${signed(latest.courage)}。</p>
    ${latest.betterAnswer ? `<p><b>参考表达：</b>${latest.betterAnswer}</p>` : ""}
  `;

  historyList.innerHTML = "";
  state.history.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.scene}：${item.level}${item.score ? `，${item.score} 分` : ""}`;
    historyList.appendChild(li);
  });
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "请求失败");
  }
  return data;
}

async function loadStatus() {
  try {
    const response = await fetch("/api/status");
    const data = await response.json();
    aiStatus.textContent = data.aiEnabled ? `在线 AI：${data.model}` : "本地 AI 模拟";
  } catch {
    aiStatus.textContent = "本地 AI 模拟";
  }
}

async function generateAiScene() {
  generateBtn.disabled = true;
  scoreBtn.disabled = true;
  scoreHint.textContent = "正在生成新问题...";
  aiQuestion.innerHTML = "<strong>生成中</strong><p>练习室正在布置一个新场景。</p>";

  try {
    const data = await postJson("/api/generate-scene", {
      topic: topicSelect.value,
      avoidTitle: state.aiScene?.title || "",
    });
    state.aiScene = data.scene;
    answerInput.value = "";
    aiQuestion.innerHTML = `
      <strong>${state.aiScene.title}</strong>
      <p>${state.aiScene.prompt}</p>
      <p>${state.aiScene.description}</p>
    `;
    scoreBtn.disabled = false;
    generateBtn.textContent = "再生成一题";
    scoreHint.textContent = state.aiScene.source === "ai" ? "由在线 AI 生成" : "由本地模拟 AI 生成";
  } catch (error) {
    aiQuestion.innerHTML = `<strong>生成失败</strong><p>${error.message}</p>`;
    scoreHint.textContent = "请稍后重试";
  } finally {
    generateBtn.disabled = false;
  }
}

async function scoreAiAnswer() {
  const answer = answerInput.value.trim();
  if (!state.aiScene || !answer) {
    scoreHint.textContent = "先生成题目，并写下你的回复";
    return;
  }

  scoreBtn.disabled = true;
  scoreHint.textContent = "正在评分...";
  try {
    const data = await postJson("/api/score-answer", { scene: state.aiScene, answer });
    const result = data.result;
    state.stress = clamp(state.stress + result.stress);
    state.overthink = clamp(state.overthink + result.overthink);
    state.courage = clamp(state.courage + result.courage);
    addHistory({
      scene: state.aiScene.title,
      level: result.level,
      skill: state.aiScene.skill,
      feedback: `${result.feedback} 清晰度 ${result.scores.clarity}，礼貌度 ${result.scores.politeness}，边界感 ${result.scores.boundary}，共情度 ${result.scores.empathy}。`,
      betterAnswer: result.betterAnswer,
      score: result.total,
      stress: result.stress,
      overthink: result.overthink,
      courage: result.courage,
    });
    scoreHint.textContent = result.source === "ai" ? "在线 AI 已评分" : "本地模拟 AI 已评分";
  } catch (error) {
    scoreHint.textContent = error.message;
  } finally {
    scoreBtn.disabled = false;
  }
}

function resetPractice() {
  state.activeScene = scenes[0];
  state.aiScene = null;
  state.stress = 60;
  state.overthink = 65;
  state.courage = 35;
  state.history = [];
  $("#reportPractice").textContent = "还没开始";
  $("#reportLevel").textContent = "待生成";
  $("#reportSkill").textContent = "选择一个场景开始";
  reportScore.textContent = "暂无";
  feedbackBox.innerHTML = "<strong>小提示</strong><p>这里不是考试。你只是在练习把想法说得更清楚一点。</p>";
  historyList.innerHTML = "";
  aiQuestion.innerHTML = "<strong>等待生成</strong><p>选择一个主题，让 AI 给你一个新的社交小场景。</p>";
  answerInput.value = "";
  generateBtn.textContent = "生成问题";
  scoreBtn.disabled = true;
  scoreHint.textContent = "生成题目后即可作答";
  render();
}

function render() {
  renderMeters();
  if (state.mode === "fixed") {
    renderScenes();
    renderStage();
  }
}

$("#fixedModeBtn").addEventListener("click", () => showMode("fixed"));
$("#aiModeBtn").addEventListener("click", () => showMode("ai"));
$("#homeBtn").addEventListener("click", () => showMode("start"));
$("#resetBtn").addEventListener("click", resetPractice);
generateBtn.addEventListener("click", generateAiScene);
scoreBtn.addEventListener("click", scoreAiAnswer);

loadStatus();
showMode("start");
