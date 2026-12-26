(() => {
  'use strict';
  const blockTags = new Set(['p', 'li', 'h2', 'h3', 'h4', 'blockquote']);
  const inlineTags = new Set(['em', 'strong', 'b', 'i', 'sup', 'sub', 'br']);
  const normal = text => text.replace(/\s+/g, ' ').trim();
  function render(doc, article, prose, figure, extra) {
    const firstRef = article.startRef || article.refs[0], alias = ref => article.pageAliases?.[ref] || ref;
    let serial = 0;
    const captionIndexes = new Map();
    const mark = (element, ref) => { element.dataset.articlePage = alias(ref || firstRef); element.dataset.articleAnchor = String(serial++); return element; };
    const header = document.createElement('header'); header.className = 'article-title';
    // The same page number can be on more than one part of the source: the parts after the first are named 20.2, 20.3…
    const pageKeys = new Map(), pageCounts = new Map();
    if (article.format === 'native') for (const page of doc.querySelectorAll('page')) {
      const ref = String(alias(page.getAttribute('page-num'))), count = (pageCounts.get(ref) || 0) + 1;
      pageCounts.set(ref, count); pageKeys.set(page, count > 1 ? ref + '.' + count : ref);
    }
    const headerRef = article.format === 'native' ? (pageKeys.get(doc.querySelector('articleTitle')?.closest('page')) || firstRef) : firstRef;
    const translatedHeader = extra.translations?.[String(headerRef)];
    const localizedTitle = (() => { try { return localStorage.getItem('cinefex-language') === 'it' && article.title_it ? article.title_it : article.title; } catch { return article.title; } })();
    const h = document.createElement('h1'); h.textContent = article.format === 'indexed' ? localizedTitle : (translatedHeader?.heading || localizedTitle); header.append(h);
    let sourceTitle = null, byline = null;
    if (article.format === 'native') {
      sourceTitle = doc.querySelector('articleTitle');
      const next = sourceTitle?.nextElementSibling;
      if (next && /^(?:(?:interview|written|story|text|article|artwork)\s+)?by\b/i.test(normal(next.textContent))) byline = next;
    }
    if (byline || article.author) {
      const author = document.createElement('p'); author.textContent = translatedHeader?.byline || (byline ? normal(byline.textContent) : 'By ' + article.author); header.append(author);
    }
    prose.append(mark(header, firstRef));
    function copy(node, ref, inCaption = false, translationPage = null) {
      if (node.nodeType === Node.TEXT_NODE) return document.createTextNode(node.textContent);
      if (node.nodeType !== Node.ELEMENT_NODE || node === sourceTitle || node === byline) return document.createDocumentFragment();
      const tag = node.localName;
      if (['script', 'style', 'iframe', 'object', 'embed', 'form', 'input', 'button', 'link', 'meta'].includes(tag)) return document.createDocumentFragment();
      if (tag === 'page') {
        ref = alias(node.getAttribute('page-num')) || ref;
        const pageNumber = translationPage = pageKeys.get(node) || String(node.getAttribute('page-num') || ref);
        const translated = extra.translations?.[pageNumber];
        if (translated && (translated.translation || Array.isArray(translated.captions) || Array.isArray(translated.footers))) {
          const section = mark(document.createElement('section'), ref);
          section.className = 'article-translated-page';
          const chunks = (translated.translation || '').replace(/\*\*/g, '').split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);
          // Keep each translated paragraph and its figures in the same sequence
          // as the native Reading View source. Captions stay inside their figures.
          // The paragraphs of a caption belong to their figure, not to the text.
          const isPicture = element => element.localName === 'img' || [...element.classList].some(name => name.startsWith('img-group')) && Boolean(element.querySelector('img'));
          const sourceParagraphs = [...node.querySelectorAll('p')].filter(paragraph => !paragraph.closest('.footer') && ![...node.querySelectorAll('[class*="img-group"]')].some(group => isPicture(group) && group.contains(paragraph)));
          let footerIndex = 0;
          const chunksByParagraph = new Map(sourceParagraphs.map(paragraph => [paragraph, []]));
          if (sourceParagraphs.length) {
            chunks.forEach((chunk, index) => {
              const sourceIndex = Math.min(sourceParagraphs.length - 1, Math.floor(index * sourceParagraphs.length / chunks.length));
              chunksByParagraph.get(sourceParagraphs[sourceIndex]).push(chunk);
            });
          }
          const appendSourceContent = source => {
            for (const child of source.children || []) {
              if (child.localName === 'p') {
                const own = chunksByParagraph.get(child) || []; chunksByParagraph.delete(child);
                for (const chunk of own) {
                  const paragraph = mark(document.createElement('p'), ref);
                  paragraph.textContent = chunk;
                  if (/^A che punto|^A quale punto|^Quando/i.test(chunk)) paragraph.className = 'article-question';
                  section.append(paragraph);
                }
              } else if (isPicture(child)) {
                section.append(copy(child, ref, false, pageNumber));
              } else if (child.classList?.contains('footer')) {
                const footer = translated.footers?.[footerIndex++];
                if (typeof footer === 'string') {
                  const credit = mark(document.createElement('div'), ref);
                  credit.className = 'article-credit';
                  credit.textContent = footer;
                  section.append(credit);
                } else section.append(copy(child, ref, false, pageNumber));
              } else appendSourceContent(child);
            }
          };
          appendSourceContent(node);
          // Whatever has not found its place is shown at the end of the page: translated text is never lost.
          for (const chunk of sourceParagraphs.length ? [...chunksByParagraph.values()].flat() : chunks) {
            const paragraph = mark(document.createElement('p'), ref);
            paragraph.textContent = chunk;
            section.append(paragraph);
          }
          return section;
        }
      }
      if (tag === 'img' || (node.className.split?.(/\s+/).some(c => c.startsWith('img-group')) && node.querySelector('img'))) {
        const originals = tag === 'img' ? [node] : [...node.querySelectorAll('img')];
        const images = [], seen = new Set();
        for (const image of originals) {
          const item = article.images[image.getAttribute('src')];
          if (!item) throw Error('An article image is unavailable');
          if (!seen.has(item.url)) { images.push(item); seen.add(item.url); }
        }
        const caption = document.createDocumentFragment();
        const pageKey = String(translationPage || ref || firstRef), translated = extra.translations?.[pageKey];
        const hasSourceCaption = normal(node.textContent).trim().length > 0;
        const captionIndex = captionIndexes.get(pageKey) || 0;
        if (hasSourceCaption) captionIndexes.set(pageKey, captionIndex + 1);
        const translatedCaption = hasSourceCaption ? translated?.captions?.[captionIndex] : undefined;
        if (typeof translatedCaption === 'string') caption.append(document.createTextNode(translatedCaption));
        else for (const source of node.querySelectorAll('.caption')) for (const child of source.childNodes) caption.append(copy(child, ref, true));
        return mark(figure(images, caption), ref);
      }
      let result;
      if (inlineTags.has(tag) || blockTags.has(tag) || ['ol', 'ul'].includes(tag)) result = document.createElement(tag);
      else if (tag === 'a') {
        const href = node.getAttribute('href') || '';
        if (/^https?:\/\//i.test(href)) {
          result = document.createElement('a'); result.href = href; result.target = '_blank'; result.rel = 'noopener noreferrer';
        } else if (/^(?:mailto:|ns:\/\/(?:Page|Video)\/|reader:\/\/state\/)/i.test(href)) {
          result = document.createElement('a'); result.href = href; result.dataset.readerRoute = 'true';
          result.addEventListener('click', event => { event.preventDefault(); window.CinefexReaderRoute?.(href); });
        } else if (/^#[\w.-]+$/.test(href)) {
          result = document.createElement('a'); result.href = href;
        } else result = document.createElement('span');
      } else result = document.createElement(['page', 'div'].includes(tag) ? 'div' : 'span');
      if (tag === 'page') result.className = 'article-source-page';
      if (node.classList.contains('footer')) result.className = 'article-credit';
      if (node.classList.contains('caption')) result.className = 'article-caption';
      for (const child of node.childNodes) result.append(copy(child, ref, inCaption, translationPage));
      if (!inCaption && (blockTags.has(tag) || result.className === 'article-credit')) mark(result, ref);
      return result;
    }
    if (article.format === 'native') {
      for (const child of doc.body.childNodes) prose.append(copy(child, firstRef));
    } else if (article.format === 'indexed') {
      CinefexIndexedContent.render(article, prose, figure, mark, extra);
    } else if (article.format === 'interactive') {
      CinefexInteractiveContent.render(doc, article, prose, figure, mark, extra);
    } else {
      let paragraph = null;
      for (let index = 0; index < 27; index++) {
        const ref = '15.' + (index + 1), page = doc.querySelector(`page[page-num="${ref}"]`);
        if (!page) throw Error('Article incomplete');
        const lines = page.textContent.split(/[\r\n]+/).map(s => s.trim()).filter(Boolean);
        const starts = article.paragraphs[index], from = index === 0 ? 3 : 0, end = lines.length - (index === 0 ? 1 : 2);
        if (index === 0 ? lines[0] !== article.title || lines.at(-1) !== 'F' : lines.at(-2) !== 'MANK' || lines.at(-1) !== `${index + 1} / 27`) throw Error('Article format changed');
        const cuts = [...new Set([from, ...starts, end])].sort((a, b) => a - b);
        for (let j = 0; j < cuts.length - 1; j++) {
          const a = cuts[j], b = cuts[j + 1], fresh = starts.includes(a);
          let text = lines.slice(a, b).join(' ').replace(/\s*-\s*/g, '-');
          for (const [before, after] of Object.entries(article.replacements)) text = text.split(before).join(after);
          if (index === 0 && a === 3) text = 'F' + text;
          if (fresh || !paragraph) { paragraph = document.createElement('p'); paragraph.dataset.paragraph = ref + ':' + a; prose.append(paragraph); }
          else if (paragraph.lastElementChild.textContent.endsWith('-')) paragraph.lastElementChild.textContent = paragraph.lastElementChild.textContent.slice(0, -1);
          else text = ' ' + text;
          const span = document.createElement('span'); span.textContent = text; paragraph.append(mark(span, ref));
          if (ref === article.italicParagraph.page && a === article.italicParagraph.start) paragraph.className = 'article-credit';
        }
      }
      for (const group of article.galleries) {
        const after = prose.querySelector(`[data-paragraph="${group.after}"]`);
        const captionPage = doc.querySelector(`page[page-num="${group.caption}"]`);
        if (!after || !captionPage) throw Error('Gallery position unavailable');
        const caption = document.createDocumentFragment(); let text = normal(captionPage.textContent);
        for (const [before, after] of Object.entries(article.captionReplacements || {})) text = text.split(before).join(after);
        caption.append(document.createTextNode(text));
        const item = mark(figure(group.images, caption), after.lastElementChild.dataset.articlePage);
        item.dataset.galleryPage = group.caption;
        let insertion = after;
        while (insertion.nextElementSibling?.dataset.afterParagraph === group.after) insertion = insertion.nextElementSibling;
        item.dataset.afterParagraph = group.after; insertion.after(item);
      }
    }
    // Number anchors after placing the galleries so their order follows the article.
    [...prose.querySelectorAll('[data-article-anchor]')].forEach((e, i) => e.dataset.articleAnchor = String(i));
    const end = document.createElement('div'); end.className = 'article-end'; prose.append(end);
  }
  window.CinefexArticleContent = { render };
})();
