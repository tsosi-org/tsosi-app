<script setup lang="ts">
import { RouterLink } from "vue-router"

import CodeBlockAtom from "@/components/atoms/CodeBlockAtom.vue"
import ExternalLinkAtom from "@/components/atoms/ExternalLinkAtom.vue"
import StaticSectionAtom from "@/components/atoms/StaticSectionAtom.vue"
import TsosiIconAtom from "@/components/atoms/TsosiIconAtom.vue"
import { useContactModal } from "@/composables/useContactModal"
import { getPartners, type Entity } from "@/singletons/ref-data"
import { shuffleArray } from "@/utils/data-utils"
import { getEntityUrl } from "@/utils/url-utils"
import StaticContentComponent from "@/views/StaticContentView.vue"

const { openContactModal } = useContactModal()

const partners = getPartners() as Entity[]
shuffleArray(partners)
</script>

<template>
  <StaticContentComponent title="Frequently Asked Questions">
    <template #default>
      <StaticSectionAtom
        id="beta-version"
        title="What are the implications of the beta version?"
      >
        <ul>
          <li>
            Data comes from research organizations, open infrastructures,
            libraries, research funders and other organizations. The web
            platform was launched in June 2025 and its scope keeps growing.
            However, keep in mind that TSOSI is not exhaustive.
          </li>
          <li>
            TSOSI's data partly results from manual work such as attributing
            identifiers to research organizations. Data can therefore contain
            errors. If you think you have found one, please
            <a @click="openContactModal">contact us</a>.
          </li>
        </ul>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="tsosi-meaning"
        title="What does TSOSI mean and how is it pronounced?"
      >
        <p>
          TSOSI stands for
          <b>Transparency to sustain open science infrastructure</b>. It's
          pronounced like the beginning of the word "society" with a "t" at the
          beginning: "t-sosci".
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="data-source"
        title="Where does the data come from?"
      >
        <p>
          TSOSI data are not scraped from the web, but sent by research
          organizations and curated mostly manually by the TSOSI operational
          team. Organizations that share data with TSOSI are called TSOSI data
          providers. You can easily find them on the
          <RouterLink to="/explore">explore page</RouterLink>. Data can come
          from open infrastructures, universities, library consortia, research
          funders and other types of organizations. The same financial
          contribution can therefore be described by more than one data
          provider. To avoid counting a contribution twice, a de-duplication
          process is included in the curation process. The provenance of the
          data (data source) is explained in the detail view. See for example
          <span v-for="partner of partners" :key="partner.id">
            <RouterLink :to="getEntityUrl(partner)">{{
              partner?.short_name || partner.name
            }}</RouterLink
            >{{ partner !== partners[partners.length - 1] ? ", " : "." }}
          </span>
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="data-provider"
        title="Who are TSOSI data providers?"
      >
        <template #title>
          Who are <TsosiIconAtom /> TSOSI data providers?
        </template>
        <p>
          TSOSI data providers are the organizations that have shared financial
          data about support for open infrastructures with TSOSI. These can
          include, for example, research institutions, open infrastructures,
          library consortia, research funders, or government bodies. See how to
          <RouterLink to="/new-provider"
            >become a TSOSI data provider</RouterLink
          >.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="project-history"
        title="What is the project's history?"
      >
        <p>
          TSOSI officially started in September 2024, funded by the
          <ExternalLinkAtom
            :label="'French Committee for Open Science'"
            :href="'https://www.ouvrirlascience.fr/home/'"
          />, with the commitment of
          <ExternalLinkAtom
            :label="'Université Grenoble Alpes'"
            :href="'https://www.univ-grenoble-alpes.fr/english/'"
          />
          to lead the project. The idea of the platform originated in 2020
          within a research library: if everyone can see which organizations
          have financially supported an open infrastructure, then the decision
          to do the same would become much more evident.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom id="join-tsosi" title="How can I be part of TSOSI?">
        <p>
          We are eager to welcome your institution or infrastructure to
          TSOSI.org. We believe that the more data we have about financial
          support for open infrastructures, the more supporters we will attract.
          Everything you need to know is on the
          <RouterLink to="/new-provider"
            >Become a TSOSI data provider</RouterLink
          >
          page. You can also review the data needed in our
          <ExternalLinkAtom
            :label="'data collection schema'"
            :href="'https://github.com/tsosi-org/data-collection-schema'"
          />
          on Github, and
          <a @click="openContactModal">contact us</a> to be part of this
          exciting initiative.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="why-dont-i-see-the-support-made-by-my-organization"
        title="Why don't I see the support made by my organization?"
      >
        <p>
          TSOSI's data only comes from
          <RouterLink :to="'#data-provider'">its data providers</RouterLink>.
          You are very welcome to be part of this, so that all your support can
          be included. See how to
          <RouterLink to="/new-provider"
            >become a TSOSI data provider</RouterLink
          >.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="doaj-or-doab-page-missing-institution"
        title="From the DOAJ or DOAB page, why can I not see my institution?"
      >
        <p>
          First, note that TSOSI has DOAJ and DOAB financial data starting in
          2021. This is indicated on the TSOSI platform, in the middle of their
          webpage. Secondly, and only for the DOAJ, note that for 2021, TSOSI
          did not have the breakdown data, but only intermediary entities, such
          as library consortia. These two factors can explain why you don't see
          your institution's contribution.
        </p>
      </StaticSectionAtom>

      <!-- SCOPE AND DEFINITION -->

      <StaticSectionAtom
        id="open-science-infrastructure-meaning"
        title="What do you mean by open science infrastructure?"
      >
        <p>
          Open Science combines various movements and practices aiming to make
          multilingual scientific knowledge openly available. Open science
          infrastructure encompasses software, standards, protocols, services,
          platforms, and organizations that allow scholarly stakeholders to
          practise, develop, think about, and observe open science.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="contracts-or-transfers"
        title="Is TSOSI more related to contracts or transfers between stakeholders?"
      >
        <p>
          Two levels can be used to describe support between an organization and
          an infrastructure. The first is the administrative level, which
          relates to contracts, agreements, subscriptions, or programs. It
          covers the type of agreement and the terms or conditions involved. The
          second is the financial level, which includes the date of the
          financial transfer, the sender and recipient, and the amount
          transferred. For its launch, TSOSI focuses solely on the financial
          level. Therefore, it does not display information such as the duration
          of the contracts.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="how-does-tsosi-manage-its-url"
        title="How does TSOSI manage its URLs?"
      >
        <p>
          Every entity in TSOSI has a persistent unique identifier that consists
          of the letter T followed by six random digits, such as
          <CodeBlockAtom
            :content="'T361809'"
            :inline="true"
            :background="true"
          />. This identifier is then used in the URL:
          <CodeBlockAtom
            :content="'https://tsosi.org/T361809'"
            :inline="true"
            :background="true"
          />. These identifiers and URLs are persistent. You can safely copy and
          share an entity URL to link to your organization within TSOSI. When
          entities are merged, the deprecated entity's URL automatically
          redirects to the retained one, ensuring that existing links remain
          valid.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="data-update-frequency"
        title="How often is the data updated?"
      >
        <p>
          It depends on the source of data. The lowest frequency at which the
          data are updated is once a year; the maximum frequency could be once a
          day. For example, the SciPost financial data are updated once a week
          thanks to its software, which includes an API (see the
          <ExternalLinkAtom
            :label="'subsidies page on scipost.org'"
            :href="'https://scipost.org/finances/subsidies/'"
          />).
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom id="data-access" title="How can I access the data?">
        <p>
          Below each table and graph, you can find an
          <CodeBlockAtom
            :content="'export button'"
            :inline="true"
            :background="true"
          />, which allows you to get the data. Moreover, we have an open API:
          see how to use it in this
          <ExternalLinkAtom
            :label="'API use cases'"
            :href="'https://github.com/tsosi-org/api-use-cases'"
          />
          repository.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="data-license"
        title="What license is applied to the data?"
      >
        <p>
          Re-use of TSOSI's data is highly encouraged! Data is shared under a CC
          BY-SA license. Just cite tsosi.org and apply the same license — see
          our
          <RouterLink :label="''" :to="'/pages/legal-notice'"
            >Legal notice page</RouterLink
          >
          for more details. We'd love to hear about how you're using the data,
          so feel free to
          <a @click="openContactModal">let us know</a>!
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="what-does-the-date-column-refer-to"
        title="What does the date column refer to?"
      >
        <p>
          The date field is relative: it can represent either when the
          contribution was made or when it was received. Both dates are shown in
          the detail view; in the main table, the date of reception is
          prioritized. Also, the date precision depends on the data TSOSI
          receives and may be at the year, year–month, or year–month–day level.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="logos-and-descriptions"
        title="How does TSOSI get logos and descriptions?"
      >
        <p>
          Logos and descriptions come from Wikipedia and Wikimedia Commons. We
          retrieve them using Research Organization Registry (ROR) and Wikidata
          identifiers. These identifiers are added semi-automatically to the
          collected data. Is your logo or description missing?
          <RouterLink :to="'#add-logo'">See how to solve that</RouterLink>.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="amounts-undisclosed"
        title="Why are the support amounts undisclosed sometimes?"
      >
        <p>
          While using the app, you may notice that some amounts are visible
          while others are undisclosed. This is because each infrastructure that
          shares data with TSOSI can choose whether or not to display the
          amounts. For example, on the DOAJ page, amounts are undisclosed by
          default, but when a university becomes a TSOSI data provider, the
          amount of its support to DOAJ is shown.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="currency-change"
        title="How is the currency conversion managed?"
      >
        <p>
          We provide converted amounts for the currencies involved in one of our
          registered transfers. The amounts are calculated using
          <ExternalLinkAtom :href="'https://data.bis.org/topics/XRU'">
            bilateral exchange rates from the Bank for International
            Settlements</ExternalLinkAtom
          >
          (which provides daily rates). We then compute the rate to be used for
          each transfer, depending on the accuracy of the transfer date:
        </p>
        <ul>
          <li>Daily accuracy: exact daily rate</li>
          <li>
            Monthly or yearly accuracy: average rate over the given month or
            year
          </li>
        </ul>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="organization-names"
        title="How are multilingual organization names handled?"
      >
        <p>The name of the organization comes, in order of priority:</p>
        <ul>
          <li>
            from the attached ROR record: we use the preferred label as it
            appears on the record page.
          </li>
          <li>
            from the attached Wikidata item: we use the English label if there's
            one, otherwise we use the default label.
          </li>
        </ul>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="entities-hierarchies"
        title="Does TSOSI include relationships and hierarchies within an organization?"
      >
        <p>
          TSOSI relies on the
          <ExternalLinkAtom href="https://ror.org/"
            >ROR registry</ExternalLinkAtom
          >. If the organization has a ROR identifier, it benefits from its
          parent-child relations (see the
          <ExternalLinkAtom
            href="https://ror.org/about/faqs/#does-ror-support-relationships-and-hierarchies"
            >ROR FAQ on relationships</ExternalLinkAtom
          >). This means that when support is provided by a child entity, it is
          also displayed under all the parent organizations. For example,
          support from the
          <RouterLink to="/entities/03hxzy361">Institute of Physics</RouterLink>
          (a sub-entity of the University of Amsterdam) is also displayed under
          the
          <RouterLink to="/entities/04dkp9463"
            >University of Amsterdam</RouterLink
          >.
        </p>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="organization-types"
        title="What do the types of organizations mean?"
      >
        <p>
          Each organization in TSOSI has a single type, which describes what it
          mainly is:
        </p>
        <ul>
          <li>
            <b>Research performing organization</b>: universities, research
            institutes and other organizations that carry out research.
          </li>
          <li>
            <b>Funder</b>: organizations whose main activity is to fund
            research.
          </li>
          <li>
            <b>Library consortium</b>: association of libraries that coordinate
            resources and negotiate collectively.
          </li>
          <li>
            <b>Infrastructure</b>: organizations that run open science
            infrastructure, such as services, platforms, databases, registries,
            software or standards used by the research community.
          </li>
          <li>
            <b>Company</b>: for-profit companies, including commercial
            publishers.
          </li>
          <li><b>Other</b>: everything else.</li>
        </ul>
        <p>
          Types are assigned semi-automatically based on open data (TSOSI, ROR,
          Wikidata and OpenAlex) and curated byt the TSOSI team. The method is
          explained in
          <RouterLink to="/pages/blog/2026-12-15-entity-types/"
            >this blog post</RouterLink
          >. If the type of your organization looks wrong, please
          <a @click="openContactModal">contact us</a>.
        </p>
      </StaticSectionAtom>

      <!-- ENRICHMENT BY THE USER -->
      <StaticSectionAtom
        id="add-logo"
        title="How can I add the logo of my organization?"
      >
        <p>
          Very good idea! You will need a Wikidata record of your organization
          and your logo file. Here is the process:
        </p>
        <ol>
          <li>
            Add your logo to Wikimedia Commons. Here is an example:
            <ExternalLinkAtom
              :label="'https://commons.wikimedia.org/wiki/File:Logo_Universit%C3%A9_Grenoble_Alpes_2020.svg'"
              :href="'https://commons.wikimedia.org/wiki/File:Logo_Universit%C3%A9_Grenoble_Alpes_2020.svg'"
            />
          </li>

          <li>
            Go to the Wikidata record of your institution and click on "add
            statement"
          </li>

          <li>Add the following property: "logo image" (P154)</li>

          <li>
            In the new field, copy-paste the title of the file you have uploaded
            to Wikimedia Commons, <i>e.g.</i>
            <CodeBlockAtom
              :content="'File:Logo_Université_Grenoble-Alpes_(2020).jpg'"
              :inline="true"
              :background="true"
            />
          </li>

          <li>That's it! Your logo will be included in TSOSI in 24 hours</li>
        </ol>
      </StaticSectionAtom>

      <StaticSectionAtom
        id="add-wiki-description"
        title="How can I add a description of my organization?"
      >
        <p>
          You will need both a Wikidata record and a Wikipedia entry for your
          organization. Here is the process:
        </p>
        <ol>
          <li>
            Enrich or create the Wikipedia entry of your organization in
            English.
          </li>

          <li>
            At the very bottom of the Wikidata record of your organization, add
            this Wikipedia entry in the Wikipedia box, <i>e.g.</i>
            <ExternalLinkAtom
              :label="'https://www.wikidata.org/wiki/Q945876'"
              :href="'https://www.wikidata.org/wiki/Q945876'"
              class="wikidata-inline-link"
            />.
          </li>

          <li>
            That's it! The description will be included in TSOSI in 24 hours.
          </li>
        </ol>
      </StaticSectionAtom>
    </template>
  </StaticContentComponent>
</template>
