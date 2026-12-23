---
layout: archive
title: "Sitemap"
permalink: /sitemap/
author_profile: true
---

{% assign talks = site.talks | where_exp: "talk", "talk.url != '/talks/cv'" %}
<ul>
  <li><a href="{{ '/' | relative_url }}">Home</a>
    <ul>
      <li><a href="{{ '/' | relative_url }}#education">Education</a></li>
      <li><a href="{{ '/' | relative_url }}#haa">Awards</a></li>
      <li><a href="{{ '/' | relative_url }}#experience">Academic and Professional Experience</a></li>
    </ul>
  </li>
  {% if talks.size > 0 %}
  <li><a href="{{ '/talks/' | relative_url }}">Talks and presentations</a></li>
  {% endif %}
</ul>
