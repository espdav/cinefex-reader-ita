(() => {
  'use strict';
  function render(article, prose, figure, mark, extra) {
    if (!extra || !extra.index || !Array.isArray(extra.index.pages)) throw Error('Indexed article text index unavailable');
    if (!article.indexCrc || typeof article.indexCrc !== 'object') throw Error('Indexed article checksums unavailable');
    const data = extra.index;
    const translations = extra.translations || {};
    const translatedRefs = new Set();
    const captionIndexes = new Map();
    const pages = new Map((data?.pages || []).map(page => [page[0], page[2]]));
    for (const [ref, expected] of Object.entries(article.indexCrc)) {
      const text = pages.get(ref);
      if (text === undefined) throw Error('Article page unavailable');
      let crc = 0xffffffff;
      for (const byte of new TextEncoder().encode(text)) {
        crc ^= byte;
        for (let bit = 0; bit < 8; bit++) crc = crc & 1 ? 0xedb88320 ^ (crc >>> 1) : crc >>> 1;
      }
      if (((crc ^ 0xffffffff) >>> 0) !== expected) throw Error('Article index changed');
    }
    function text(part) {
      let value = pages.get(part.index).slice(part.start, part.end);
      for (const [start, end, replacement] of [...(part.patches || [])].reverse()) value = value.slice(0, start) + replacement + value.slice(end);
      return part.dropEnd ? value.slice(0, -part.dropEnd) : value;
    }
    for (const block of article.blocks) {
      const translated = translations[String(block.ref)];
      if (block.type !== 'figure' && translated?.translation) {
        if (translatedRefs.has(String(block.ref))) continue;
        translatedRefs.add(String(block.ref));
        translated.translation.split(/\n\s*\n/).map(value => value.trim()).filter(Boolean).forEach(value => {
          const paragraph = document.createElement('p');
          paragraph.textContent = value;
          if (/^A che punto|^A quale punto|^Quando/i.test(value)) paragraph.className = 'article-question';
          prose.append(mark(paragraph, block.ref));
        });
        continue;
      }
      const content = document.createDocumentFragment();
      block.parts.forEach((part, i) => {
        const span = document.createElement('span');
        const value = (i && part.join !== '' ? ' ' : '') + text(part);
        if (!i && block.speaker) {
          const name = document.createElement('strong'); name.textContent = value.slice(0, block.speaker);
          span.append(name, document.createTextNode(value.slice(block.speaker)));
        } else span.textContent = value;
        content.append(block.type === 'figure' ? span : mark(span, part.index));
      });
      if (block.type === 'figure') {
        const pageKey = String(block.ref);
        const captionIndex = captionIndexes.get(pageKey) || 0;
        captionIndexes.set(pageKey, captionIndex + 1);
        const translatedCaption = translated?.captions?.[captionIndex];
        const caption = document.createDocumentFragment();
        if (typeof translatedCaption === 'string') caption.append(document.createTextNode(translatedCaption));
        else caption.append(content);
        prose.append(mark(figure(block.images, caption), block.ref));
      } else {
        const paragraph = document.createElement(block.type === 'h2' ? 'h2' : 'p');
        if (block.credit) paragraph.className = 'article-credit';
        if (block.caption) paragraph.className = 'article-caption';
        if (block.question) paragraph.className = 'article-question';
        paragraph.append(content); prose.append(paragraph);
      }
    }
  }
  window.CinefexIndexedContent = { render };
})();
