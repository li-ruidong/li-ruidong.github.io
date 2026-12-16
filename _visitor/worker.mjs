import { DurableObject } from 'cloudflare:workers';

const SITE = 'https://li-ruidong.com';
const headers = {
  'Access-Control-Allow-Origin': SITE,
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'Vary': 'Origin'
};

// Hong Kong has no daylight saving changes. A window includes today and 29 prior dates.
const dayNumber = () => Math.floor((Date.now() + 8 * 3600000) / 86400000);
const isoDate = day => new Date(day * 86400000).toISOString().slice(0, 10);

export class VisitorCounter extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec('CREATE TABLE IF NOT EXISTS counts (day INTEGER NOT NULL, region TEXT NOT NULL, views INTEGER NOT NULL, PRIMARY KEY(day, region)) WITHOUT ROWID');
    this.sql.exec('CREATE TABLE IF NOT EXISTS start (id INTEGER PRIMARY KEY, day INTEGER NOT NULL)');
    this.day = null;
    this.snapshot = null;
  }

  // Old dates are rolled into a single historical total for each region.
  run(region, report) {
    const today = dayNumber();
    const first = today - 29;
    if (this.day !== today) {
      this.ctx.storage.transactionSync(() => {
        this.sql.exec(`INSERT INTO counts(day,region,views)
          SELECT 0,region,SUM(views) FROM counts WHERE day>0 AND day<? GROUP BY region
          ON CONFLICT(day,region) DO UPDATE SET views=views+excluded.views`, first);
        this.sql.exec('DELETE FROM counts WHERE day>0 AND day<?', first);
      });
      this.day = today;
      this.snapshot = null;
    }
    if (region) {
      this.sql.exec('INSERT OR IGNORE INTO start VALUES(1,?)', today);
      this.sql.exec(`INSERT INTO counts VALUES(?,?,1)
        ON CONFLICT(day,region) DO UPDATE SET views=views+1`, today,region);
      this.snapshot = null;
    }
    if (!report) return null;
    if (!this.snapshot) {
      const started = this.sql.exec('SELECT day FROM start WHERE id=1').toArray()[0];
      const regions = this.sql.exec(`SELECT region, SUM(views) AS total,
        SUM(CASE WHEN day >= ? THEN views ELSE 0 END) AS recent
        FROM counts GROUP BY region ORDER BY region`, first).toArray();
      this.snapshot = {since: started ? isoDate(started.day) : null, through: isoDate(today), regions};
    }
    return this.snapshot;
  }
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    const origin = request.headers.get('Origin');
    if (request.method === 'GET' && path === '/ready') {
      return new Response(null, {status:204,headers:{...headers,'Cache-Control':'private, max-age=300'}});
    }
    const write = request.method === 'POST' && (path === '/view' || path === '/view-and-stats');
    const read = request.method === 'GET' && path === '/stats';
    if (!read && !write) return new Response(null,{status:404,headers});
    if ((write || origin) && origin !== SITE) return new Response(null,{status:403,headers});
    const agent = request.headers.get('User-Agent') || '';
    const skip = !agent || /bot\b|crawler|spider|headless|lighthouse|preview|prerender|slurp|googleother|bingpreview|monitor|python-requests|curl\//i.test(agent)
      || request.headers.get('DNT') === '1' || request.headers.get('Sec-GPC') === '1';
    const code = request.cf?.country;
    const region = write && !skip ? (/^[A-Z]{2}$/.test(code) ? code : 'XX') : null;
    const report = read || path === '/view-and-stats';
    if (!report && !region) return new Response(null,{status:204,headers});
    const counter = env.COUNTER.getByName('li-ruidong.com');
    const stats = await counter.run(region,report);
    if (!report) return new Response(null,{status:204,headers});
    // The current region is returned only to this requesting browser, never in /stats.
    return Response.json(region ? {...stats,current:region} : stats,{headers});
  }
};
