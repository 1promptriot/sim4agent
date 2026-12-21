// Lists the sim4 MCP tools and calls the public "status" tool with the official MCP TypeScript SDK (no sign-in).
//   npm install @modelcontextprotocol/sdk && node list_tools.mjs
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';

const url = new URL(process.env.SIM4_MCP || 'https://sim4agent.com/mcp');
const client = new Client({ name: 'sim4-example', version: '1.0.0' });
await client.connect(new StreamableHTTPClientTransport(url));
const { tools } = await client.listTools();
for (const t of tools) console.log(`${t.annotations?.readOnlyHint ? 'read ' : 'write'}  ${t.name.padEnd(17)} ${t.title || ''}`);
const status = await client.callTool({ name: 'status', arguments: {} });
console.log('\nstatus:', status.content?.[0]?.text);
await client.close();
