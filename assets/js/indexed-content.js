(() => {
  'use strict';
  function render(article, prose, figure, mark, extra) {
    if (!extra || !extra.index || !Array.isArray(extra.index.pages)) throw Error('Indexed article text index unavailable');
    if (!article.indexCrc || typeof article.indexCrc !== 'object') throw Error('Indexed article checksums unavailable');
    const data = extra.index;
    const translations = extra.translations || {};
    const translatedRefs = new Set(), captionIndexes = new Map(), blockIndexes = new Map();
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
      const pageKey = String(block.ref), translated = translations[pageKey];
      if (block.type !== 'figure' && Array.isArray(translated?.blocks)) {
        const index = blockIndexes.get(pageKey) || 0, item = translated.blocks[index];
        if (!item || item.type !== block.type || typeof item.text !== 'string') throw Error('Translated indexed block mapping mismatch on page ' + pageKey);
        const element = document.createElement(item.type === 'h2' ? 'h2' : 'p');
        element.textContent = item.text;
        if (['credit', 'caption', 'question'].includes(item.class)) element.className = 'article-' + item.class;
        prose.append(mark(element, block.ref));
        blockIndexes.set(pageKey, index + 1);
        continue;
      }
      if (block.type !== 'figure' && translated?.translation) {
        if (translatedRefs.has(pageKey)) continue;
        translatedRefs.add(pageKey);
        translated.translation.split(/\n\s*\n/).map(value => value.trim()).filter(Boolean).forEach(value => {
          const paragraph = document.createElement('p');
          paragraph.textContent = value;
          if (/^A che punto|^A quale punto|^Quando/i.test(value)) paragraph.className = 'article-question';
          prose.append(mark(paragraph, block.ref));
        });
        continue;
      }
      const content = document.createDocumentFragment();
      (block.parts || []).forEach((part, i) => {
        const span = document.createElement('span');
        const value = (i && part.join !== '' ? ' ' : '') + text(part);
        if (!i && block.speaker) {
          const name = document.createElement('strong'); name.textContent = value.slice(0, block.speaker);
          span.append(name, document.createTextNode(value.slice(block.speaker)));
        } else span.textContent = value;
        content.append(block.type === 'figure' ? span : mark(span, part.index));
      });
      if (block.type === 'figure') {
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
    for (const [ref, count] of blockIndexes) {
      if (count !== translations[ref].blocks.length) throw Error('Translated indexed block count mismatch on page ' + ref);
    }
    for (const [ref, count] of captionIndexes) {
      if (Array.isArray(translations[ref]?.captions) && translations[ref].captions.length !== count) {
        throw Error('Translated indexed caption count mismatch on page ' + ref);
      }
    }
  }
  window.CinefexIndexedContent = { render };
})();
