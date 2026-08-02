import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { Tabs } from '@base-ui/react/tabs';

const app = createElement(Tabs.Root, { defaultValue: '1' }, [
  createElement(Tabs.List, null, [
    createElement(Tabs.Tab, { value: '1' }, 'Tab 1'),
    createElement(Tabs.Tab, { value: '2' }, 'Tab 2')
  ]),
  createElement(Tabs.Panel, { value: '1' }, 'Panel 1'),
  createElement(Tabs.Panel, { value: '2' }, 'Panel 2')
]);

console.log(renderToString(app));
