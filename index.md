---
layout: default
title: Home
---

<section class="hero">
  <p class="eyebrow">DATA PLATFORMS · CLOUD · ARCHITECTURE</p>
  <h1>Rabindra Jaiswal</h1>
  <div class="social-links" aria-label="Social profiles">
    <a href="https://linkedin.com/in/rabinjais7" target="_blank" rel="noopener noreferrer" aria-label="Rabindra Jaiswal on LinkedIn" title="LinkedIn">
      <svg width="20" height="20" viewBox="0 0 24 24" role="img" aria-hidden="true">
        <path d="M5.34 7.83H2.16V21h3.18V7.83zM3.75 2A1.85 1.85 0 1 0 3.75 5.7 1.85 1.85 0 0 0 3.75 2zM21.84 13.42c0-3.97-2.12-5.82-4.95-5.82a4.28 4.28 0 0 0-3.89 2.14V7.83H9.82V21H13v-6.52c0-1.72.33-3.38 2.45-3.38 2.1 0 2.13 1.96 2.13 3.49V21h3.18l.08-7.58z"/>
      </svg>
    </a>
    <a href="https://x.com/JaisRabin" target="_blank" rel="noopener noreferrer" aria-label="Rabin Jais on X" title="X">
      <svg width="20" height="20" viewBox="0 0 24 24" role="img" aria-hidden="true">
        <path d="M18.9 2H22l-6.77 7.74L23.2 22h-6.24l-4.89-6.39L6.47 22H3.36l7.25-8.29L2.98 2h6.4l4.42 5.84L18.9 2zm-1.1 17.84h1.72L8.44 4.05H6.61L17.8 19.84z"/>
      </svg>
    </a>
  </div>
  <h2>Data Architect &amp; Engineering Leader</h2>
  <p class="intro">I design and build modern data platforms, helping teams turn complex data systems into reliable, scalable products.</p>
  <p><a class="button primary" href="{{ '/achievement/' | relative_url }}">Recent achievements</a> <a class="button secondary" href="{{ '/blog/' | relative_url }}">Read the blog</a> <a class="button secondary" href="{{ '/tweets/' | relative_url }}">Recent posts</a></p>
  <p class="muted">Microsoft Fabric · Databricks · Snowflake · Spark · Python</p>
</section>
<section class="section">
  <p class="eyebrow">LATEST WRITING</p><h2>Recent articles</h2>
  {% for post in site.posts limit:5 %}
  <a class="post" href="{{ post.url | relative_url }}"><div><h3>{{ post.title }}</h3><p>{{ post.excerpt | strip_html | truncate: 160 }}</p></div><span class="date">{{ post.date | date: "%b %-d, %Y" }}</span></a>
  {% endfor %}
  <p><a href="{{ '/blog/' | relative_url }}">All articles →</a></p>
</section>
