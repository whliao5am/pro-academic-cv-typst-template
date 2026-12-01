#import "../lib.typ": *

#assert(link-svg.starts-with("<svg"))
#assert(link-svg.ends-with("</svg>"))

#show: resume.with(
  font-settings: (
    font-family: "Libertinus Serif",
    font-size: 10pt,
    author-font-size: 25pt,
    lang: "en",
  ),
)

== List alignment
- BulletOne single-line item
  - BulletTwo nested item
    - BulletThree third-level item
- BulletWrap wraps onto another line: #lorem(45)

#r2c2-entry(
  entry-header-args: (
    top-left: [EntryTitle], top-right: [2024–2026],
    bottom-left: [Research role], bottom-right: [Remote],
  ),
  list-items: ([EntryDetail nested description],),
)

== Numbered lists
+ NumberOne
+ NumberTwo
  + NestedNumber

#multi-line-list(list-type: "enum", [HelperOne], [HelperTwo])

== Link icons
Default #link("https://example.com/default")[#link-icon()]
Custom #link("https://example.com/custom")[#link-icon(color: red, height: 1.2em)]
