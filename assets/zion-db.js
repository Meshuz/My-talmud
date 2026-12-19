/* zion-db.js — the shared Supabase connection for the Zion sites
   (open-tnk, zion-studio, siddur). Identical copy in each repo.

   No library: plain fetch to Supabase's REST API, keeping the sites
   dependency-free. The publishable key is public by design — access is
   controlled by Row Level Security (see zion-studio/supabase/schema.sql).

   Usage:  await zionDB.insert('store_orders', { product:'…', name:'…', … });
           → resolves on success, throws on failure. */
(function(){
  const URL  = 'https://kthejmulogubopcsxywj.supabase.co';
  const KEY  = 'sb_publishable_jpNudwK8XC0BQG28lxTSqw_VzbMRn99';

  async function insert(table, row){
    const res = await fetch(`${URL}/rest/v1/${encodeURIComponent(table)}`, {
      method: 'POST',
      headers: {
        'apikey': KEY,
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal'          // visitors can insert but not read back
      },
      body: JSON.stringify(row)
    });
    if(!res.ok){
      let detail = '';
      try{ detail = (await res.json()).message || ''; }catch(e){}
      throw new Error(`zionDB ${table}: ${res.status} ${detail}`);
    }
  }

  window.zionDB = { URL, KEY, insert };
})();
