---
# Feel free to add content and custom Front Matter to this file.
# To modify the layout, see https://jekyllrb.com/docs/themes/#overriding-theme-defaults

layout: page
title: Ved Yeole
---

{% capture left_column %}
Howdy! I'm Ved Yeole, a sophomore at **Texas A&M University** pursuing a
**Bachelor of Science in Mechanical Engineering**.

I'm interested in **robotics, mechanical design and modeling, human-in-the-loop
systems, and exploration**. I enjoy turning ambiguous engineering problems into
practical prototypes and robust, manufacturable systems.

I'm currently looking for a **summer 2027 internship** where I can contribute to
robotics, automation, or mechanical product development.
{% endcapture %}

{% capture right_column %}
![Ved Yeole]({{ site.baseurl }}/assets/images/placeholder-profile.svg){: style="width: 75%; max-width: 300px; height: auto; margin-top: 45px;"}
{% endcapture %}

{% include two-column.html col1=left_column col2=right_column %}
