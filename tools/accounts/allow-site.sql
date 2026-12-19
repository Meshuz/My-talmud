-- חשבונות ציון לאתר התלמוד שלי (משולם, 19.12.2026).
-- הטבלה user_data (Supabase ‏Zion-users) מקבלת רק אתרים מוכרים בעמודת site; האתר הזה כותב site = 'my-talmud'
-- (assets/zion-auth.js עם data-site="my-talmud"). בלי השינוי הזה ההתחברות עובדת, אבל הסנכרון נכשל (הכל נשאר במכשיר).
-- להריץ פעם אחת, לפני הפריסה. ה-RLS (כל אחד רק את השורות שלו) לא משתנה.
alter table public.user_data drop constraint user_data_site_check;
alter table public.user_data add constraint user_data_site_check
  check (site = any (array['open-tnk'::text, 'zion-studio'::text, 'siddur'::text, 'my-talmud'::text]));
