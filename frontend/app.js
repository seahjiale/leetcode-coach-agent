const API_BASE = window.location.origin;

const problemInput = document.getElementById('problemInput');
const codeInput = document.getElementById('codeInput');
const hintLevelInput = document.getElementById('hintLevelInput');
const questionInput = document.getElementById('questionInput');
const askButton = document.getElementById('askButton');
const problemLookup = document.getElementById('problemLookup');
const resultCard = document.getElementById('resultCard');
const analysisCard = document.getElementById('analysisCard');
const profileCard = document.getElementById('profileCard');
const recommendationCard = document.getElementById('recommendationCard');
const statusChip = document.getElementById('statusChip');
const chatInput = document.getElementById('chatInput');
const chatButton = document.getElementById('chatButton');
const chatMessages = document.getElementById('chatMessages');
const chatToggle = document.getElementById('chatToggle');
const chatPanel = document.getElementById('chatPanel');
const chatClose = document.getElementById('chatClose');

function setStatus(text, ok = true) {
  statusChip.textContent = text;
  statusChip.style.background = ok ? 'rgba(34, 197, 94, 0.14)' : 'rgba(248, 113, 113, 0.14)';
  statusChip.style.color = ok ? '#bbf7d0' : '#fecaca';
  statusChip.style.borderColor = ok ? 'rgba(34, 197, 94, 0.25)' : 'rgba(248, 113, 113, 0.25)';
}

function addChatMessage(role, text) {
  const bubble = document.createElement('article');
  bubble.className = `chat-bubble ${role}`;
  bubble.textContent = text;
  chatMessages.appendChild(bubble);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

const QUESTION_LIBRARY = {
  '1. Two Sum': 'Given an array of integers nums and an integer target, return the indices of the two numbers such that they add up to target.',
  '2. Add Two Numbers': 'You are given two non-empty linked lists representing two non-negative integers. Add the two numbers and return the sum as a linked list.',
  '3. Longest Substring Without Repeating Characters': 'Given a string s, find the length of the longest substring without repeating characters.',
  '4. Median of Two Sorted Arrays': 'Given two sorted arrays nums1 and nums2 of size m and n, return the median of the two sorted arrays.',
  '5. Longest Palindromic Substring': 'Given a string s, return the longest palindromic substring in s.',
  '6. Zigzag Conversion': 'Convert a string into a zigzag pattern and read line by line.',
  '7. Reverse Integer': 'Given a 32-bit signed integer x, reverse digits of x.',
  '8. String to Integer (atoi)': 'Implement the myAtoi function to convert a string to an integer.',
  '9. Palindrome Number': 'Given an integer x, return true if x is a palindrome.',
  '10. Regular Expression Matching': 'Implement regular expression matching with support for . and *.',
  '11. Container With Most Water': 'Given n non-negative integers height, find two lines that together with the x-axis form a container with the most water.',
  '12. Integer to Roman': 'Convert an integer to its Roman numeral representation.',
  '13. Roman to Integer': 'Convert a Roman numeral to an integer.',
  '14. Longest Common Prefix': 'Write a function to find the longest common prefix string among an array of strings.',
  '15. 3Sum': 'Given an integer array nums, return all unique triplets that sum to zero.',
  '16. 3Sum Closest': 'Return the sum of three integers closest to a target.',
  '17. Letter Combinations of a Phone Number': 'Given a string containing digits 2-9, return all possible letter combinations.',
  '19. Remove Nth Node From End of List': 'Remove the nth node from the end of a linked list and return its head.',
  '20. Valid Parentheses': 'Given a string s containing just parentheses, determine if the input string is valid.',
  '21. Merge Two Sorted Lists': 'Merge two sorted linked lists and return it as a sorted list.',
  '22. Generate Parentheses': 'Generate all valid combinations of n pairs of parentheses.',
  '23. Merge k Sorted Lists': 'Merge k sorted linked lists into one sorted list.',
  '26. Remove Duplicates from Sorted Array': 'Given a sorted array nums, remove duplicates in-place and return the new length.',
  '27. Remove Element': 'Remove all occurrences of a value in-place and return the new length.',
  '28. Implement strStr': 'Implement strstr to find the first occurrence of a needle in a haystack.',
  '29. Divide Two Integers': 'Divide two integers without using multiplication, division, or mod.',
  '31. Next Permutation': 'Implement next permutation, which rearranges numbers into the lexicographically next greater permutation.',
  '33. Search in Rotated Sorted Array': 'Search a target value in a rotated sorted array and return its index.',
  '34. Find First and Last Position of Element in Sorted Array': 'Given a sorted array, return the first and last positions of a target value.',
  '35. Search Insert Position': 'Given a sorted array and target, return index of target or insertion position.',
  '36. Valid Sudoku': 'Determine if a 9x9 Sudoku board is valid.',
  '39. Combination Sum': 'Return all unique combinations that sum to a target.',
  '40. Combination Sum II': 'Return all unique combinations of candidates that sum to a target with limited use.',
  '42. Trapping Rain Water': 'Given n non-negative integers representing elevation, compute water trapped.',
  '45. Jump Game II': 'Return the minimum number of jumps to reach the last index.',
  '46. Permutations': 'Given an array of distinct integers, return all possible permutations.',
  '48. Rotate Image': 'Rotate an n x n matrix 90 degrees clockwise.',
  '49. Group Anagrams': 'Group strings by anagrams.',
  '50. Pow(x, n)': 'Implement x to the power n.',
  '53. Maximum Subarray': 'Find the contiguous subarray with the largest sum and return its sum.',
  '54. Spiral Matrix': 'Return all elements of the matrix in spiral order.',
  '55. Jump Game': 'Return true if you can reach the last index.',
  '56. Merge Intervals': 'Merge overlapping intervals into a single interval list.',
  '62. Unique Paths': 'Count the number of unique paths from top-left to bottom-right.',
  '64. Minimum Path Sum': 'Find the path with minimum sum from top-left to bottom-right.',
  '70. Climbing Stairs': 'You are climbing a staircase with n steps. You can take 1 or 2 steps at a time.',
  '73. Set Matrix Zeroes': 'Set all elements in a row or column to zero when a zero is found.',
  '75. Sort Colors': 'Sort an array containing only 0, 1, and 2.',
  '76. Minimum Window Substring': 'Find the minimum window in s that contains all characters in t.',
  '78. Subsets': 'Return all subsets of a set of distinct integers.',
  '79. Word Search': 'Given an m x n board and a word, determine if the word exists in the grid.',
  '88. Merge Sorted Array': 'Merge two sorted arrays into one sorted array.',
  '94. Binary Tree Inorder Traversal': 'Return the inorder traversal of a binary tree.',
  '98. Validate Binary Search Tree': 'Determine if a binary tree is a valid BST.',
  '104. Maximum Depth of Binary Tree': 'Return the maximum depth of a binary tree.',
  '121. Best Time to Buy and Sell Stock': 'Find the best time to buy and sell a stock once.',
  '125. Valid Palindrome': 'Determine if a string is a palindrome ignoring non-alphanumeric characters.',
  '136. Single Number': 'Find the number that appears once while others appear twice.',
  '141. Linked List Cycle': 'Determine if a linked list has a cycle.',
  '152. Maximum Product Subarray': 'Find the contiguous subarray with the largest product.',
  '153. Find Minimum in Rotated Sorted Array': 'Find the minimum element in a rotated sorted array.',
  '169. Majority Element': 'Find the majority element in an array.',
  '198. House Robber': 'Return the maximum money you can rob without robbing adjacent houses.',
  '206. Reverse Linked List': 'Reverse a singly linked list.',
  '217. Contains Duplicate': 'Return true if any value appears at least twice.',
  '238. Product of Array Except Self': 'Return an array of products of all elements except itself.',
  '242. Valid Anagram': 'Determine if two strings are anagrams.',
  '268. Missing Number': 'Find the missing number in an array from 0 to n.',
  '300. Longest Increasing Subsequence': 'Return the length of the longest strictly increasing subsequence.',
  '322. Coin Change': 'Return the fewest number of coins to make up an amount.',
  '347. Top K Frequent Elements': 'Return the k most frequent elements.',
  '424. Longest Repeating Character Replacement': 'Find the longest substring with at most k replacements.',
  '509. Fibonacci Number': 'Return the nth Fibonacci number.',
};

function fillProblemFromLookup() {
  const query = problemLookup.value.trim();

  if (!query) {
    setStatus('Pick a LeetCode question first', false);
    return;
  }

  const normalizedQuery = query.toLowerCase();
  const match = Object.entries(QUESTION_LIBRARY).find(([title]) => {
    const titleLower = title.toLowerCase();
    const numberOnly = query.replace(/[^\d]/g, '');
    return titleLower.includes(normalizedQuery) || titleLower.includes(numberOnly);
  });

  const chosenTitle = match ? match[0] : query;
  const chosenPrompt = match
    ? match[1]
    : 'Use this problem context for the coaching session. If you have the exact LeetCode prompt, paste it here instead.';

  problemInput.value = `LeetCode problem: ${chosenTitle}.\n\n${chosenPrompt}`;
  setStatus('Problem statement auto-filled', true);
}

function renderAnalysis(analysis) {
  if (!analysis) {
    analysisCard.innerHTML = '<p class="empty-state">No analysis available yet.</p>';
    return;
  }

  const categories = (analysis.categories || []).join(', ');
  const objectives = (analysis.learning_objectives || []).map(item => `• ${item}`).join('<br>');
  const mistakes = (analysis.common_mistakes || []).map(item => `• ${item}`).join('<br>');

  analysisCard.innerHTML = `
    <p><strong>Difficulty:</strong> ${analysis.difficulty || 'Unknown'}</p>
    <p><strong>Categories:</strong> ${categories}</p>
    <p><strong>Prerequisites:</strong> ${(analysis.prerequisite_concepts || []).join(', ')}</p>
    <p><strong>Learning goals:</strong><br>${objectives || 'None listed yet.'}</p>
    <p><strong>Common mistakes:</strong><br>${mistakes || 'None listed yet.'}</p>
  `;
}

function renderProfile(profile) {
  if (!profile) {
    profileCard.innerHTML = '<p class="empty-state">Profile updates will appear here after each session.</p>';
    return;
  }

  const scores = Object.entries(profile.skill_scores || {})
    .sort((a, b) => a[1] - b[1])
    .slice(0, 6)
    .map(([topic, score]) => `<li><span>${topic}</span><strong>${score}%</strong></li>`)
    .join('');

  profileCard.innerHTML = `
    <p><strong>Solved:</strong> ${profile.solved_problems?.length || 0}</p>
    <p><strong>Attempted:</strong> ${profile.attempted_problems?.length || 0}</p>
    <p><strong>Weakest areas:</strong></p>
    <ul class="score-list">${scores || '<li>None yet</li>'}</ul>
  `;
}

function renderRecommendations(recommendations) {
  if (!recommendations || !recommendations.length) {
    recommendationCard.innerHTML = '<p class="empty-state">No recommendations generated yet.</p>';
    return;
  }

  recommendationCard.innerHTML = recommendations
    .map(item => `
      <article class="recommend-card">
        <h3>${item.title}</h3>
        <p class="meta-line">${item.topic} • ${item.difficulty}</p>
        <p>${item.reason}</p>
      </article>
    `)
    .join('');
}

async function askCoach(questionText) {
  if (!problemInput.value.trim()) {
    addChatMessage('coach', 'Please paste the LeetCode problem statement first so the coach has context.');
    setStatus('Missing problem', false);
    return;
  }

  const question = questionText.trim();
  if (!question) {
    return;
  }

  addChatMessage('user', question);
  setStatus('Coach is answering…');
  chatButton.disabled = true;

  try {
    const response = await fetch(`${API_BASE}/hint`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        problem: problemInput.value,
        user_code: codeInput.value,
        hint_level: Number(hintLevelInput.value),
        question,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'The hint service returned an error.');
    }

    addChatMessage('coach', data.hint);
    resultCard.textContent = data.hint;
    renderAnalysis(data.analysis);
    renderProfile(data.profile);
    renderRecommendations(data.recommendations);
    setStatus(`Hint level ${data.hint_level}`, true);
  } catch (error) {
    addChatMessage('coach', `Sorry — ${error.message}`);
    setStatus('Chat request failed', false);
  } finally {
    chatButton.disabled = false;
  }
}

async function getHint() {
  if (!problemInput.value.trim()) {
    resultCard.innerHTML = '<p class="empty-state">Please paste the LeetCode problem statement first.</p>';
    setStatus('Missing problem', false);
    return;
  }

  setStatus('Thinking…');
  askButton.disabled = true;
  resultCard.innerHTML = '<p class="empty-state">Getting your hint from the coach…</p>';

  try {
    const response = await fetch(`${API_BASE}/hint`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        problem: problemInput.value,
        user_code: codeInput.value,
        hint_level: Number(hintLevelInput.value),
        question: questionInput.value,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'The hint service returned an error.');
    }

    resultCard.textContent = data.hint;
    renderAnalysis(data.analysis);
    renderProfile(data.profile);
    renderRecommendations(data.recommendations);
    setStatus(`Hint level ${data.hint_level}`, true);
  } catch (error) {
    resultCard.innerHTML = `<p class="empty-state">${error.message}</p>`;
    setStatus('Request failed', false);
  } finally {
    askButton.disabled = false;
  }
}

function sendChatMessage() {
  const text = chatInput.value.trim();
  if (!text) return;
  askCoach(text);
  chatInput.value = '';
}

function toggleChatPopup() {
  const isOpen = chatPanel.classList.toggle('open');
  chatPanel.setAttribute('aria-hidden', String(!isOpen));
}

askButton.addEventListener('click', getHint);
problemLookup.addEventListener('change', fillProblemFromLookup);
problemLookup.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    fillProblemFromLookup();
  }
});
chatToggle.addEventListener('click', toggleChatPopup);
chatClose.addEventListener('click', () => {
  chatPanel.classList.remove('open');
  chatPanel.setAttribute('aria-hidden', 'true');
});
chatButton.addEventListener('click', sendChatMessage);
chatInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    sendChatMessage();
  }
});
