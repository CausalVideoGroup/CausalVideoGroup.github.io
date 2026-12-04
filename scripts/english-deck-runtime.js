/* Localize labels rendered from stable source-language lookup keys. */
(() => {
  'use strict';
  const data = document.getElementById('english-runtime-labels');
  const labels = data ? JSON.parse(data.textContent) : {};
  const keys = Object.keys(labels).sort((a, b) => b.length - a.length);
  const cjk = /[\u3400-\u9fff]/;
  function translate(text) {
    if (!cjk.test(text)) return text;
    const trimmed = text.trim();
    if (labels[trimmed]) return text.replace(trimmed, labels[trimmed]);
    let result = text;
    for (const key of keys) if (result.includes(key)) result = result.split(key).join(labels[key]);
    return result;
  }
  function localize(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      if (node.parentElement?.closest('script,style,textarea,[contenteditable="true"]')) return;
      const value = translate(node.nodeValue);
      if (value !== node.nodeValue) node.nodeValue = value;
    } else if (node.nodeType === Node.ELEMENT_NODE) {
      if (node.matches('script,style,textarea,[contenteditable="true"]')) return;
      for (const attribute of ['title', 'alt', 'aria-label']) {
        if (node.hasAttribute(attribute)) {
          const value = translate(node.getAttribute(attribute));
          if (value !== node.getAttribute(attribute)) node.setAttribute(attribute, value);
        }
      }
      for (const child of node.childNodes) localize(child);
    }
  }
  localize(document.body);
  new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'characterData') localize(record.target);
      else for (const node of record.addedNodes) localize(node);
    }
  }).observe(document.body, {subtree: true, childList: true, characterData: true});
})();
