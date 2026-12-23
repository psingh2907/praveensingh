import type { MDXComponents } from "mdx/types";
import Link from "next/link";
import { AtAGlance, FlowDiagram, Gotcha, MergeDiagram, Note, ShortAnswer, Takeaways } from "@/blog/components";
import { CodeFigure } from "@/blog/code-figure";
import { imageSize } from "@/blog/image-size";
import { ListFigure } from "@/components/list-demo";
import { ThreadsFigure } from "@/components/threads-demo";

// How Markdown in blog posts renders (required by @next/mdx). Typography is
// in globals.css under .post-body; this maps links and code blocks and
// makes the post components available without imports.
const components: MDXComponents = {
  a: ({ href = "", children, ...props }) =>
    href.startsWith("/") || href.startsWith("#") ? (
      <Link href={href} {...props}>
        {children}
      </Link>
    ) : (
      <a href={href} target="_blank" rel="noreferrer" {...props}>
        {children}
      </a>
    ),
  img: ({ src, alt = "", ...props }) => (
    // eslint-disable-next-line @next/next/no-img-element -- GIFs and screenshots served as they are
    <img src={src} alt={alt} loading="lazy" decoding="async" {...(typeof src === "string" && imageSize(src))} {...props} />
  ),
  figure: (props) =>
    "data-rehype-pretty-code-figure" in props ? <CodeFigure {...props} /> : <figure {...props} />,
  table: (props) => (
    <div className="table-wrap">
      <table {...props} />
    </div>
  ),
  AtAGlance,
  FlowDiagram,
  Gotcha,
  ListFigure,
  MergeDiagram,
  Note,
  ShortAnswer,
  Takeaways,
  ThreadsFigure,
};

export function useMDXComponents(): MDXComponents {
  return components;
}
