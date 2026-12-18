import Link from "next/link";
import { PageShell } from "@/components/page-shell";

// One <title> on the 404 page: Next's built-in 404 adds its own, next to the
// site title from the root layout. Next marks this page noindex.
export default function NotFound() {
  return (
    <PageShell title="Page not found" crumbs={[{ name: "Home", path: "/" }]}>
      <article className="px-6 py-10 md:px-12">
        <h1 className="text-2xl font-semibold tracking-tight">
          Page not found
        </h1>
        <p className="mt-3">
          That address does not exist. Try the{" "}
          <Link href="/blog" className="underline">
            blog
          </Link>{" "}
          or go back to the{" "}
          <Link href="/" className="underline">
            home page
          </Link>
          .
        </p>
      </article>
    </PageShell>
  );
}
