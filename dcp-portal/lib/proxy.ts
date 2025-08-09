import type { NextRequest } from 'next/server';
function targetFromEnv(service: 'importer'|'cleaner'|'integrations') {
  const key = { importer:'IMPORTER_INTERNAL_HOSTPORT', cleaner:'CLEANER_INTERNAL_HOSTPORT', integrations:'INTEGRATIONS_INTERNAL_HOSTPORT' }[service];
  const hp = process.env[key as keyof NodeJS.ProcessEnv] as string | undefined;
  if (!hp) throw new Error(`${key} not set`);
  return `http://${hp}`;
}
export async function proxyFetch(req: NextRequest, service: 'importer'|'cleaner'|'integrations', subpath: string) {
  const url = new URL(req.url);
  const target = `${targetFromEnv(service)}${subpath}${url.search || ''}`;
  const init: RequestInit = {
    method: req.method,
    headers: Object.fromEntries(req.headers),
    body: req.body ? await req.blob() : undefined,
    redirect: 'manual',
  };
  const res = await fetch(target, init);
  const body = await res.arrayBuffer();
  return new Response(body, { status: res.status, headers: res.headers });
}
