# Modified by Ved Yeole, 2026. Original work licensed under Apache 2.0.
from .renderer import Renderer

from types import SimpleNamespace
import json
import re
import requests
import urllib.parse
from bs4 import BeautifulSoup


class JekyllRenderer(Renderer):
    def __init__(self, dest: str):
        self._dest = dest
        self._order_index = 1

    def _detail_permalink(self, section: str, item: SimpleNamespace) -> str:
        slug = getattr(
            item,
            "slug",
            re.sub(r"[^a-z0-9]+", "-", item.title.lower()).strip("-"),
        )
        return f"/{section}/{slug}/"

    def _write_detail_page(
        self, section: str, item: SimpleNamespace, dest: str
    ) -> None:
        details = getattr(item, "details", None)
        if details is None:
            return

        permalink = self._detail_permalink(section, item)
        content = '\n\n'.join([
            f"## Objective\n\n{details.objective}",
            "## Outcomes\n\n" + '\n'.join(f"- {outcome}" for outcome in details.outcomes),
            "## Contributions\n\n" + '\n'.join(f"- {item}" for item in details.contributions),
            f"## Technical details\n\n{details.technical_details}",
            "## Skills\n\n" + '\n'.join(f"- {skill}" for skill in details.skills),
        ])
        images = []
        for index, image in enumerate(getattr(details, "images", []), start=1):
            image_url = (
                f"{{{{ '{image}' | relative_url }}}}"
                if image.startswith("/")
                else image
            )
            images.append(f"![Visual {index}]({image_url})")
        images_markdown = '\n\n'.join(images)
        if section == "experience":
            metadata = " | ".join(
                value for value in (
                    item.company,
                    getattr(item, "location", ""),
                    f"{item.start} - {item.end}",
                )
                if value
            )
        else:
            metadata = f"{item.start} - {item.end}"
        metadata_html = (
            f'<p class="detail-metadata"><em>{metadata}</em></p>'
            if metadata
            else ""
        )

        page = (
            "---\n"
            "layout: page\n"
            f"title: {json.dumps(item.title)}\n"
            f"permalink: {permalink}\n"
            "menu: false\n"
            f"---\n\n{metadata_html}\n\n"
            "{% capture detail_content %}\n"
            f"{content}\n"
            "{% endcapture %}\n\n"
            "{% capture detail_images %}\n"
            f"{images_markdown}\n"
            "{% endcapture %}\n\n"
            "{% include project-detail.html content=detail_content images=detail_images %}\n"
        )
        slug = permalink.strip("/").replace("/", "_")
        with open(f"{dest}/rendered_detail_{slug}.md", 'w') as md:
            md.write(page)

    def _make_preamble(self, title: str, permalink: str) -> str:
        result = f"""---
layout: page
title: {title}
permalink: {permalink}
menu: true
order: {self._order_index}
---
"""
        self._order_index += 1
        return result

    def _experience(self, src: SimpleNamespace, dest: str) -> None:
        result_list = []

        with open(f"{dest}/rendered_experience.md", 'w') as md:
            md.write(self._make_preamble("Work Experience", "/experience/"))
            for i, experience in enumerate(src.experience):
                detail_url = (
                    self._detail_permalink("experience", experience)
                    if getattr(experience, "details", None) is not None
                    else ""
                )
                result_list += [
                    "{% capture experience_" + str(i) + " %}",
                    *[f"- {bullet}" for bullet in experience.bullets],
                    "{% endcapture %}",
                    "{% include experience-listing.html "
                      + f"title='{experience.title}' "
                      + f"company='{experience.company}' "
                      + f"location='{experience.location}' "
                      + f"start='{experience.start}' "
                      + f"end='{experience.end}' "
                      + f"detail_url='{detail_url}' "
                      + f"bullets=experience_{i} "
                      + " %}"
                ]
            md.write('\n'.join(result_list))
        for experience in src.experience:
            self._write_detail_page("experience", experience, dest)

    def _get_opengraph_url(self, url: str) -> str:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            og_tag = soup.find("meta", property="og:image")
            if og_tag and og_tag.get("content"):
                return og_tag["content"]
        except requests.RequestException:
            pass
        placehold_params = {"text": url}
        return f"https://placehold.co/400x400?{urllib.parse.urlencode(placehold_params)}"

    def _projects(self, src: SimpleNamespace, dest: str) -> None:
        result_list = []
        columns = ["left_column", "right_column"]
        column_index = 0

        with open(f"{dest}/rendered_projects.md", 'w') as md:
            md.write(self._make_preamble("Projects", "/projects/"))

            for project in src.projects:
                text_column = f"{columns[column_index % 2]}_{column_index}"
                image_column = f"{columns[(column_index + 1) % 2]}_{column_index}"
                project_url = getattr(project, "url", None)
                project_image = getattr(project, "image", None)
                if project_url:
                    title = f"### [{project.title}]({project_url})"
                else:
                    title = f"### {project.title}"

                if project_image:
                    image = f"![{project.title}]({project_image})"
                elif project_url:
                    image = f"![{project.title}]({self._get_opengraph_url(project_url)})"
                else:
                    image = ""
                detail_url = self._detail_permalink("projects", project)
                detail_link = (
                    f"\n\n[Learn more]({detail_url})"
                    if getattr(project, "details", None) is not None
                    else ""
                )
                result_list = [
                    title,
                    "{% capture " + text_column + " %}",
                    f"*{project.start} - {project.end}*",
                    *[f"- {bullet}" for bullet in project.bullets],
                    detail_link,
                    "{% endcapture %}",
                    "{% capture " + image_column + " %}",
                    image,
                    "{% endcapture %}",
                    "{% include two-column.html col1=" + f"left_column_{column_index}" + " col2=" + f"right_column_{column_index}" + " %}",
                    "<hr />"
                ]
                md.write('\n'.join(result_list) + '\n\n')
                column_index += 1
                self._write_detail_page("projects", project, dest)

    def _skills_certifications(self, src: SimpleNamespace, dest: str) -> None:
        result_list = []

        with open(f"{dest}/rendered_skills_certifications.md", 'w') as md:
            md.write(self._make_preamble("Skills & Certifications", "/skills-certifications/"))
            for category, items in src.skills.__dict__.items():
                category_label = (
                    category.replace("_and_", " & ")
                    .replace("_", " ")
                    .title()
                    .replace("Cad", "CAD")
                    .replace("Ai ", "AI ")
                )
                result_list += [
                    "{% capture " + category + "_list %}",
                    *[f"- {item}" for item in items],
                    "{% endcapture %}",
                    "{% include dropdown-list.html " 
                      + f"title='{category_label}' "
                      + f"content={category}_list "
                      + f"short=true"
                      + " %}"
                ]
            result_list += [
                "{% capture certifications_list %}",
                *[f"- {certification}" for certification in src.certifications],
                "{% endcapture %}",
                "{% include dropdown-list.html title='Certifications' content=certifications_list %}"
            ]
            md.write('\n'.join(result_list) + '\n\n')

    def render(self, src: SimpleNamespace) -> None:
        self._experience(src, self._dest)
        self._projects(src, self._dest)
        self._skills_certifications(src, self._dest)
