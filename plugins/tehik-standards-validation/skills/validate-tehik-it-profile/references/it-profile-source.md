---
type: "Guideline"
doc_role: juhend
title: "IT-profiil (versioon 4.1)"
description: "Sotsiaalministeeriumi valitsemisala riist- ja tarkvara ning e-teenuste haldamise ja arendamise infotehnoloogiline profiil — tehnoloogiavalikud ja nõuded arendusprojektidele. V4.1 (kinnitatud 21.08.2026): MinIO/Zeebe/MIM/Redis ajakohastused, Kestra õigele reale, Playwright eelistatuks, AI-profiili andmekaitsereeglid."
tags: [core, it-development, it-profiil]
timestamp: 2026-11-04
access: public
source_file: "native"
---

# IT-Profiil / IT-Profile

**Versioon / Version: 4.1**

**Sotsiaalministeeriumi valitsemisala riist- ja tarkvara ning e-teenuste üldine haldamise ja arendamise infotehnoloogiline profiil**

**General information technology profile of the administration and development of hardware and software and e-services in the Ministry of Social Affairs**

## Üldsätted / General

| Nr / No. | Eesti | English |
|----------|-------|---------|
| **1.** | Infotehnoloogilise profiili (edaspidi IT profiili) eesmärgid on: | The goals of the information technology profile (hereafter IT profile) are: |
| 1.1 | kirjeldada Tervise ja Heaolu Infosüsteemide Keskuse poolt hallatava riist- ja tarkvara tüüpkonfiguratsioone ja nende miinimumparameetreid; | describe the standard configurations of hardware and software managed by the Center for Health and Welfare Information Systems (hereinafter TEHIK) and their minimum parameters; |
| 1.2 | haldus-, hooldus- ja koolituskulude vähendamine olemasolevale infosüsteemile; | reduction of administrative, maintenance and training costs for the existing information system; |
| 1.3 | tekkida võivate probleemide ja kulude minimeerimine läbi erinevate infosüsteemi osade integreerimise; | minimization of problems and costs that may arise through the integration of various parts of the information system; |
| 1.4 | jätkuva arengu garanteerimine kõigile kasutatavatele infotehnoloogilistele (edaspidi IT) lahendustele Sotsiaalministeeriumi haldusalas; | guaranteeing continued development of all information technology (hereinafter IT) solutions used in the administrative area of the Ministry of Social Affairs; |
| 1.5 | kasutatava tarkvara ja riistvara ühtsuse saavutamine, mille abil on tsentraliseeritud hangete kaudu võimalik märkimisväärselt kokku hoida; | Unity of the software and hardware used will result in achieving significant savings through centralized procurement; |
| 1.6 | süsteemidele mõjuvate turvariskide minimeerimine; | minimization of security risks affecting the systems; |
| 1.7 | tekitada süsteemide kasutajatele efektiivne, turvaline ja mugav töökeskkond; | create an effective, safe and comfortable working environment for users; |
| **2.** | Karbitoodete valikul ja implementeerimisel rakendada IT profiili võimalikult suurel mahul. IT profiilist kõrvalekalded on lubatud, kui need on möödapääsmatud ja TEHIK arhitektuurinõukogus kooskõlastatud; | When selecting and implementing Off the Shelf Software, the IT profile must be applied as much as possible. Deviations from the IT profile are allowed if they are unavoidable and approved by the TEHIK architectural council; |
| **3.** | IT profiili korrigeeritakse vastavalt vajadusele kuid mitte harvemini kui üks kord aastas. Muudetud IT profiil kinnitatakse TEHIK arhitektuurinõukogu poolt; | The IT profile is adjusted as needed, but at least once a year. The modified IT profile is approved by the TEHIK architectural council. |
| **4.** | Tehnoloogia valikul on selgesõnalised kriteeriumid litsentsitüüp (OSI-heakskiidetud avatud lähtekood vs *source-available* vs proprietaarne) ja valitsemismudel (sihtasutuse/fondi hallatav vs üksiku tarnija kontrolli all). Üksiku tarnija kontrolli all olevaid avatud lähtekoodiga tooteid tuleb hinnata ümberlitsentseerimise ja arenduse seiskumise riski suhtes (pretsedendid: Redis, Terraform, Zeebe, MinIO, VMware); | Licence type (OSI-approved open source vs source-available vs proprietary) and governance model (foundation-governed vs controlled by a single vendor) are explicit selection criteria. Open-source products controlled by a single vendor must be assessed for relicensing and abandonment risk (precedents: Redis, Terraform, Zeebe, MinIO, VMware); |

## Tehnilised nõuded e-teenustele, lähtudes TEHIK'u hallatavatest infosüsteemidest ja infrastruktuurist / Technical requirements for e-services based on information systems and infrastructure managed by TEHIK

| Nr / No. | Eesti | English |
|----------|-------|---------|
| **1.** | IT toodete ja komponentide valiku põhimõtted | The principles of selection of IT products and components are: |
| 1.1 | sama funktsionaalsusega, kuid erinevate tootjate komponentide arv peab olema viidud miinimumini. Standard riistvara soetamisel eelistada soovitavalt ühe tootja seadmeid, mis tagab kogu IT infrastruktuuri parema toimivuse ja seadmete ühilduvuse; | with the same functionality, but the number of components from different manufacturers must be kept to a minimum. When purchasing standard hardware, it is advisable to prefer equipment from one manufacturer, which ensures better performance of the entire IT infrastructure and equipment compatibility; |
| 1.2 | kõik valitud tooted peavad vastama kehtivatele standarditele, eelistada tuleb avatud standardeid; | all selected products must meet current standards, open standards must be preferred; |
| 1.3 | testistaadiumis (beta, release candidate jne) tarkvara võib kasutada ainult testimise eesmärgil; | software in the test stage (beta, release candidate, etc.) may only be used for testing purposes; |
| 1.4 | komponendid ja tooted peavad vastama asutuse poolt määratud turvareeglitele; | components and products must meet the security rules set by the institution; |
| 1.5 | komponentide ja toodete, mis ei ole antud dokumendis kajastatud, kasutusele võtmine vajab eelnevat arhitektuurinõukogu heakskiitu; | All components and products not mentioned require prior agreement with the TEHIK architectural council; |

## Kehtib nii olemasolevate süsteemide uuendamise kui ka uute süsteemide loomise kohta / Applies to building brand new systems and also to refactoring existing systems

Veergude staatused põhinevad TEHIKu tehnoloogiaradaril (Tech Radar). / The column statuses are based on TEHIK's Tech Radar.

| Staatus / Status | Eesti | English |
|------------------|-------|---------|
| **Eelistatud / Preferred** | Soovitud tehnoloogia — soovime, et uutes ja uuendatavates lahendustes kasutatakse just seda. | The desired technology — we want this to be used in new and upgraded solutions. |
| **Aktsepteeritav / Acceptable** | Lubatud kasutada juhul, kui eelistatud tehnoloogia ei ole teostatav, koos põhjendusega, miks eelistatust ei kasutata. | Allowed when the preferred technology is not feasible, together with a justification for why the preferred option is not used. |
| **Mitte valida / Do not select** | Majast väljuv tehnoloogia — tuleb asendada ja uutes lahendustes mitte kasutada. | Technology being phased out — it must be replaced and not used in new solutions. |

| **Komponent<br>(Component)** | **Eelistatud<br>(Preferred)** | **Aktsepteeritav<br>(Acceptable)** | **Mitte valida<br>(Do not select)** | **Kommentaarid<br>(Comments)** |
|------------------------------|-------------------------------|------------------------------------|--------------------------------------|--------------------------------|
| **Kliendi kiht (Client Layer)** | | | | |
| **Lauaarvuti ja sülearvuti OS / keskkond (Desktop & laptop client OS / environment)** | -   Windows | | -   Linux<br>-   macOS | |
| **Lauaarvuti ja sülearvuti kliendi kasutajaliides (Desktop & laptop client user interface)** | -   Chromium based<br>-   Firefox | -   Safari (väline klient / external client) | | |
| **Mobiilse kliendi OS / keskkond (Mobile client OS / environment)** | -   Android perekond (Android family)<br>-   iOS | | | |
| **Mobiilse kliendi kasutajaliides (Mobile client user interface)** | -   Chromium based<br>-   Firefox<br>-   Safari | -   Multi platform frameworks<br><br>-   Flutter<br>-   Kotlin Multiplatform<br>-   React Native<br><br>-   Native app | -   Multi platform frameworks<br><br>-   .Net based<br>-   Nativescript<br>-   Ionic | |
| **Esitluskiht (Presentation Layer)** | | | | |
| **Sisuhaldussüsteem (Content management system)** | -   Drupal | -   Strapi\[1\]<br>-   WikiJS\[1\]<br>-   Payload\[1\] | -   Joomla!<br>-   WordPress | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Esitluskihi raamistik (Presentation framework (View))** | -   JavaScript<br><br>-   TypeScript<br>-   Angular<br>-   React | -   Next.JS\[1\] | -   Java<br><br>-   JSP<br>-   JSF<br><br>-   iFrame<br>-   Microsoft .Net<br>-   Python | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Veebiserver (Web server)** | -   Nginx | -   Apache HTTP server | -   Microsoft IIS<br>-   HAProxy\[1\] | \[1\] HAProxy ei ole veebiserver; koormusjaoturina on see aktsepteeritav — vt rida "Koormusjaotur" (HAProxy is not a web server; as a load balancer it is acceptable — see the "Traffic management" row) |
| **Funktsionaalne testimine (Functional testing)** | -   Playwright | -   Selenium\[1\]<br>-   Selenide\[1\]<br>-   Cypress\[2\] | | \[1\] Olemasolevate testikomplektide haldamiseks; uued testikomplektid eelistatult Playwrightiga (For maintaining existing test suites; new suites preferably in Playwright)<br><br>\[2\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Rakenduskiht (Application Layer)** | | | | |
| **Rakenduse raamistik (Application framework)** | -   Spring\[1\]<br>-   Spring boot | -   Quarkus\[2\] | -   Micronaut<br><br>-   C#<br><br>-   .Net<br>-   .Net Framework<br>-   ASP.NET<br>-   Entity Framework Core | \[1\] Kogu Springi perekond (All Spring family)<br><br>\[2\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Protsessimootor (Workflow Engine)** | | | -   Zeebe\[1\] | \[1\] Kuni versioonini 8.5 (k.a) on toodangus kasutamine ilma kommertslitsentsita lubatud; alates versioonist 8.6 (Camunda License v1, okt 2024) nõuab toodang kommertslitsentsi. Uusi lahendusi Zeebe peale mitte ehitada; olemasolevad hoida versioonil ≤8.5 või planeerida asendus. (Up to and incl. 8.5, production use without a commercial licence is allowed; from 8.6 (Camunda License v1, Oct 2024) production requires a commercial licence. Do not build new solutions on Zeebe; keep existing ones on ≤8.5 or plan replacement.) |
| **Andmeloogika (Persistence framework)** | -   JPA<br>-   JDBCTemplate | -   jOOQ\[1\] | -   Hibernate\[2\]<br>-   iBatis<br>-   MyBatis | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect)<br><br>\[2\] Keeld puudutab Hibernate'i-spetsiifiliste API-de otsekasutust (Session, HQL-i erisused, @Type jne). Hibernate kui JPA teostus (Spring Booti vaikimisi provider) on lubatud — rakenduse kood peab piirduma JPA standardi API-ga. (The ban covers direct use of Hibernate-proprietary APIs (Session, HQL-specific features, @Type etc.). Hibernate as the JPA implementation (Spring Boot's default provider) is allowed — application code must stick to the standard JPA API.) |
| **Otsingumootori indeks (Search Engine Index)** | -   Elasticsearch | | | Elastic/OpenSearch hargnemine (2021): OpenSearchi-põhised päritud lahendused kooskõlastada arhitektiga (Elastic/OpenSearch fork (2021): inherited OpenSearch-based solutions must be coordinated with the architect) |
| **Integratsioon (External integration (integration to other systems))** | -   AMQP\[1\]<br>-   REST | -   GraphQL\[2\]<br>-   gRPC\[2\] | -   Oracle Advanced Queuing<br>-   SOAP | \[1\] RabbitMQ<br><br>\[2\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Andmete laadimine (Data Loading - ETL)** | -   Apache Hop<br>-   OData consumer \[1\] | -   Meltano\[2\]<br>-   Pentaho\[2\] | | \[1\] TEHIKu toode (TEHIK's product)<br><br>\[2\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Aplikatsiooniserver (Application server)** | -   Embedded Tomcat\[1\] | -   WildFly\[2\]<br>-   Jetty\[2\] | -   Webmethods Integration Server<br>-   .NET<br><br>-   MS IIS<br><br>-   Tomcat (standalone)<br>-   Apache JServ<br>-   Sun Java System Application Server<br>-   SAP<br>-   IBM WebSphere<br>-   Oracle iAS<br>-   Oracle iPlanet Web Server<br>-   WebLogic | \[1\] Spring Booti vaikimisi sisseehitatud server (Quarkuse puhul Undertow/Netty). Iseseisev juurutatav artefakt, mitte eraldi hallatav rakendusserver. (Spring Boot's default embedded server (Quarkus: Undertow/Netty). Self-contained deployable, not a separately managed application server.)<br><br>\[2\] VM põhine ja tuleb TEHIKu arhitektiga kooskõlastada (VM based and must be coordinated with TEHIK architect) |
| **API testimine (API testing)** | -   Insomnia<br>-   Bruno<br>-   SoapUI | -   Postman | | |
| **Turvatestimine (Security testing)** | -   OWASP ZAP | | | DAST / rakenduse turvatestimine (DAST / application security testing) |
| **Koormustestimine (Load testing)** | -   Jmeter<br>-   Gatling | -   Testkube\[1\] | | \[1\] Testkube ei ole koormustestimise tööriist, vaid testide orkestreerimise raamistik Kuberneteses (käivitab JMeteri, k6 jt teste) (Testkube is not a load testing tool but a test orchestration framework for Kubernetes (runs JMeter, k6 etc.)) |
| **Andmekiht (Persistence Layer / Database layer)** | | | | |
| **Andmebaasi migratsioon (Database migration)** | -   Liquibase | -   Flyway | | |
| **Relatsiooniline andmebaas (Relational DBMS)** | -   PostgreSQL | | -   MS SQL Server<br>-   Oracle DB<br>-   Sybase<br>-   MariaDB\[1\] | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Mitte ainult SQL (NoSQL)** | -   Valkey\[1\]<br>-   MongoDB\[2\] | | -   Redis\[3\]<br>-   KeyDB\[4\] | \[1\] [https://valkey.io/](https://valkey.io/)<br><br>\[2\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect)<br><br>\[3\] Redis 8 on alates 01.05.2025 taas avatud lähtekoodiga (AGPLv3), seega "suletud litsents" ei ole enam kehtiv põhjendus. Valkey jääb eelistatuks valitsemismudeli tõttu: Linux Foundationi projekti ei saa üks ettevõte ühepoolselt ümber litsentseerida, Redis on seda kommertssurvel juba korra teinud (SSPL, 2024). (Redis 8 is open source again (AGPLv3, 1 May 2025), so "proprietary" is no longer a valid rationale. Valkey stays preferred for governance: a Linux Foundation project cannot be unilaterally relicensed by one company; Redis already did so once (SSPL, 2024).)<br><br>\[4\] Arendus sisuliselt seiskunud (Development effectively stagnant) |
| **Andmeladu (Data Warehouse)** | -   Vertica | | -   Sybase IQ | |
| **Andmete replikatsioon (Data Replication)** | -   Spilo<br>-   Amazon RDS | | | |
| **Failide hoiustamine (Object Storage)** | -   AWS S3 | -   S3 protokollil põhinevad objektihoidlad (Object repositories based on the S3 protocol) | -   MinIO\[1\]<br>-   Failid andmebaasis (BLOB) (Files in the database (BLOB)) | \[1\] MinIO Community Edition ei ole enam hallatav: hooldusrežiim 12.2025, GitHub repo arhiveeritud 02.2026; arendus liikus kommertstootesse AIStor. Uutes lahendustes mitte kasutada; olemasolevad paigaldused planeerida üle S3-ühilduvale hoidlale. (MinIO Community Edition is no longer maintained: maintenance mode 12/2025, GitHub repo archived 02/2026; development moved to the commercial AIStor. Do not use in new solutions; plan migration of existing deployments to an S3-compatible store.) |
| **Infrastruktuuri kiht (Infrastructure Layer)** | | | | |
| **Kataloogiteenused (Directory services)** | -   MS Active Directory | | | |
| **Autentimine ja Ühekordne sisselogimine (Authentication and Single Sign On)** | -   GovSSO | -   TEHIK SSO\[1\] | | \[1\] TEHIK SSO on asutuseväliste kasutajate vaates liikumas toe lõppemise suunas. (TEHIK SSO is moving towards end of life) |
| **Kasutajaõiguste haldus (Authorization)** | -   Pääsuke \[1\]<br>-   TEHIK SSO AD realm\[2\] | -   TEHIK SSO + rollide api teenuse pool\[3\] (TEHIK SSO + roles api services)<br>-   MS AD (siseteenused / internal services) | | \[1\] [https://www.ria.ee/riigi-infosusteem/kesksed-platvormid-avalike-e-teenuste-pakkumiseks/paasuke](https://www.ria.ee/riigi-infosusteem/kesksed-platvormid-avalike-e-teenuste-pakkumiseks/paasuke)<br><br>\[2\] On mõeldud siseste kasutajate rollide jaoks (Is meant for internal user roles)<br><br>\[3\] TEHIK SSO on asutuseväliste kasutajate vaates liikumas toe lõppemise suunas. (TEHIK SSO for external users is moving towards end of life) |
| **Identiteedi haldus (Identity management)** | -   Microsoft Entra ID | -   MIM\[1\] | | \[1\] Tugi pikendatud: varasema 13.01.2026 asemel kuni 09.01.2029; SP3 (2026) lisas SQL Server 2022 / SharePoint SE / Exchange SE toe. Uusi lahendusi MIMi peale mitte ehitada — plaanida üleminek Entra ID / Entra ID Governance'ile. (Support extended: to Jan 9, 2029 instead of Jan 13, 2026; SP3 (2026) added SQL Server 2022 / SharePoint SE / Exchange SE support. Do not build new solutions on MIM — plan migration to Entra ID / Entra ID Governance.) [https://learn.microsoft.com/en-us/lifecycle/products/microsoft-identity-manager-2016](https://learn.microsoft.com/en-us/lifecycle/products/microsoft-identity-manager-2016) |
| **Logihaldus (Log management)** | -   Elastic Agent/Elastic Beats/Logstash<br>-   rsyslog | -   Windows Event Collector | -   Graylog | |
| **Süsteemi haldamine ja järelevalve (System management and monitoring)** | -   Prometheus<br>-   Grafana<br>-   Elastic APM | -   Zabbix | -   Nagios | |
| **Koormusjaotur (Traffic management)** | -   Nginx | -   HAProxy | | |
| **Puhverdamine (Caching)** | -   Nginx | | -   Squid<br>-   Varnish | |
| **Tööde ajastamine (Job scheduling)** | -   Application specific decision i.e. Quartz or cron, windows scheduler<br>-   k8s CronJob | -   Kestra\[1\] | | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada. Kestra on töövoogude/andmetöötluse orkestraator (sobib ka ETL-i ja protsesside jaoks), mitte konteinerite orkestraator — varem ekslikult konteinerite orkestreerimise real. (Must be coordinated with TEHIK architect. Kestra is a workflow/data orchestration platform (also fits ETL and process use), not a container orchestrator — previously listed in the wrong row.) |
| **Serveri operatsioonisüsteem (Server OS)** | -   Linux (Tootja poolt viimane pikaajalise toega või stabiilne versioon / The latest long-term supported or stable version by the manufacturer)<br><br>-   Oracle Linux<br>-   RedHat<br>-   Ubuntu | -   AlmaLinux / Rocky Linux\[1\]<br><br>-   Windows (x64) | -   Windows (x32)<br><br>-   Debian\[2\]<br>-   CentOS<br><br>-   IBM AIX<br>-   Other UNIXs | \[1\] RHEL-ühilduvad; tuleb TEHIKu arhitektiga kooskõlastada (RHEL-compatible; must be coordinated with TEHIK architect)<br><br>\[2\] Standardiseerimisotsus (vähem hallatavaid distributsioone), mitte kvaliteedihinnang (A standardization decision (fewer distributions to manage), not a quality judgement) |
| **Konteinerid (Containers)** | -   OCI compliant\[1\] | | | \[1\] [https://opencontainers.org](https://opencontainers.org) |
| **Konteinerite orkestreerimine (Container orchestration)** | -   Kubernetes | | -   Docker Swarm | |
| **Virtualiseerimine (Virtualization)** | -   VMware\[1\]<br>-   Proxmox VE | | -   Hyper-V<br>-   QEMU/KVM<br>-   OracleVM<br>-   Xen | \[1\] Broadcomi järgne litsentsirisk: ainult tellimuspõhine, hinnatõusud uuendamisel — uutel hangetel kaaluda Proxmox VE-d (Post-Broadcom licensing risk: subscription-only, renewal price increases — consider Proxmox VE in new procurements) |
| **Serveri riistvara (Server hardware)** | -   x86\_64 | | -   RISC | |
| **Varundamine (Backup)** | -   VMware<br><br>-   Veritas Netbackup<br><br>-   Kubernetes<br><br>-   S3 | -   AWS varundamine (AWS backup) | -   Symantec Backup Exec | |
| **Kettakasti riistvara (Storage hardware)** | -   SAN<br><br>-   FC >= 32 Gb/s | -   SAN<br><br>-   FC >= 16 Gb/s | -   iSCSI | Uutel hangetel arvestada NVMe-oF / NVMe-TCP suunaga (In new procurements, take the NVMe-oF / NVMe-TCP direction into account) |
| **Riistvaraline krüptomoodul (HSM - Hardware security module)** | -   Thales | | -   Utimaco | |
| **Tulemüür (Firewall)** | -   DPI (Deep packet inspection) Layer 7 Pahavara tõrje (Anti-malware) | | | |
| **Muud aspektid (Other Aspects)** | | | | |
| **Programmeerimiskeeled (Programming languages)** | -   Java<br>-   TypeScript | -   Go\[1\]<br>-   JavaScript<br>-   Kotlin\[1\]<br>-   Python\[1\]<br>-   Rust\[1\]\[2\] | -   .NET<br>-   C/C++/C#<br>-   Webmethods flow<br>-   iWay Functional Language<br>-   PHP | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect)<br><br>\[2\] Krüptograafiliste tegevuste teostamiseks (To perform cryptographic activities) |
| **Java virtuaalmasina implementatsioon (Java virtual machine implementation)** | -   OpenJDK | -   Oracle JDK<br>-   GraalVM\[1\] | | \[1\] Native-image kompileerimiseks. Kasutada avatud litsentsiga distributsioone (GraalVM Community Edition, Mandrel); Oracle GraalVM on eraldi (GFTC) litsentsitingimustega. (For native-image compilation. Use openly licensed distributions (GraalVM CE, Mandrel); Oracle GraalVM has separate (GFTC) licence terms.) |
| **Versioonihaldus (Version control system)** | -   GitLab<br><br>-   Koodivaramu\[1\]<br>-   TEHIK haldusalas olev (under TEHIK administration) | -   GitHub\[1\] | -   SVN<br>-   Atlassian Bitbucket | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Artefaktide repositoorium (Artifacts repository)** | -   JFrog artifactory<br>-   Gitlab registry | -   DockerHub\[1\]\[2\]<br>-   GitHub Packages\[1\]\[2\]<br>-   npmjs.com\[1\]\[2\] | | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect)<br><br>\[2\] Ainult avalikustamise jaoks (Only for publishing) |
| **Pidev integratsioon (Continuous integration)** | -   Gitlab CI | -   Github Actions\[1\] | -   Jenkins | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |
| **Paigalduse automaatika (Continious Deployment / Delivery)** | -   Ansible<br>-   GitLab CD (dev/test)<br>-   Helm (live)<br>-   Terraform | -   GitHub Actions\[1\]\[2\]<br>-   Argo CD\[1\] | -   Jenkins | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect)<br><br>\[2\] Ainult avalikustamise jaoks (Only for publishing) |
| **Lähtekoodi analüüs (Code analysis)** | -   SonarQube | | | |
| **Tarkvara materjalide loend (SBOM - software bill of materials)** | -   CycloneDX SBOM | | | |
| **Tarkvara materjalide loendi analüsaator (software bill of materials analysis platform)** | -   Dependency-Track\[1\] | | | \[1\] [https://dependencytrack.org](https://dependencytrack.org) |
| **Analüütika (Analytics)** | -   Tableau | -   Apache Superset\[1\]<br>-   PowerBI\[1\] | -   Webfocus<br>-   Qlik Sense<br>-   Oracle BI Publisher<br>-   SAP® Business Objects | \[1\] Tuleb TEHIKu arhitektiga kooskõlastada (Must be coordinated with TEHIK architect) |

## Serverid / Servers

| Nr / No. | Eesti | English |
|----------|-------|---------|
| **1.** | Riistvara standard | Hardware standard |
| 1.1 | X86-64 platvorm | X86-64 platform |
| 1.2 | Dubleeritud komponendid (toiteplokid, ventilaatorid jms.) | Duplicated components (power supply units, fans, etc.) |
| 1.3 | Kuumvahetatavad kettad | Hot-swappable disks |
| 1.4 | Kaughaldusliidese olemasolu koos vajalike funktsioonide litsentseeritusega (irdmeedia tugi jms.), kaughaldusliides peab toimima modernsete veebilehitsejatega ilma java/flash toeta) | Availability of a remote management interface with licensing of the necessary functions (removable media support, etc.), the remote management interface must work with modern web browsers without java/flash support) |
| 1.5 | Ostetaval riistvaral peab võimalusel olema vähemalt kaks teineteisest sõltumatut (st. ei tohi olla sama firma/grupi koosseisus) volitatud hooldus/garantiiteenuse pakkujat | The purchased hardware must have at least two independent (i.e. cannot be part of the same company/group) authorized maintenance/warranty service providers |
| 1.6 | Riistvara ostetakse reeglina kolme aastase NBD toega koos nõudega, et kriitiliste varuosade vaheladu peab olema Eestis kohapeal. | As a rule, the hardware is purchased with three years of NBD support with the requirement that the critical spare parts must be stored locally in Estonia. |

## AI Profiil / AI Profile

| Kategooria / Category | Eesti | English |
|-----------------------|-------|---------|
| **Vestlusassistendid / Chat assistants** | Claude, ChatGPT — ainult organisatsiooni hallatud (Team/Enterprise) kontodega; tarbijakontod (sh tasuta versioonid) on tööandmetega keelatud | Claude, ChatGPT — only via organization-managed (Team/Enterprise) accounts; consumer accounts (incl. free tiers) are prohibited with work data |
| **Koodiagendid ja IDE-d / Coding agents & IDEs** | Claude Code, Codex, Cursor, Antigravity, Gemini CLI — kasutamiseks TEHIKu hallatavates repositooriumides organisatsiooni kontodega; genereeritud kood läbib tavapärase koodiülevaatuse ja kvaliteedikontrolli (SonarQube, MFN) | Claude Code, Codex, Cursor, Antigravity, Gemini CLI — for use in TEHIK-managed repositories with organization accounts; generated code goes through standard code review and quality gates (SonarQube, NFRs) |
| **API-platvormid / API platforms** | AWS Bedrock (heakskiidetud EL regioonis) mudeliteenuste integreerimiseks rakendustesse; muud API-d arhitektidega kokkuleppel | AWS Bedrock (in an approved EU region) for integrating model services into applications; other APIs by agreement with the architects |
| **Pakkujad / Providers** | OpenAI, Google ja Anthropic mudelid; teised mudelid, mis pole keelatud, arhitektidega kokkuleppel | OpenAI, Google and Anthropic models; other models that are not prohibited, by agreement with the architects |
| **Piirangud / Restrictions** | Hiina ja Venemaa päritolu AI-mudelite ja -teenuste kasutamine ei ole lubatud (tarneahela risk) | Use of AI models and services of Chinese or Russian origin is not permitted (supply chain risk) |
| **Andmekaitse / Data protection** | Isikuandmeid (sh terviseandmeid) ei tohi sisestada välistesse AI-teenustesse, v.a kui on lepinguline alus (andmetöötlusleping) JA heakskiidetud paigaldus (nt AWS Bedrock EL regioonis). Mudeli treenimine TEHIKu andmetega peab olema lepinguga välistatud. Salastatud ja juurdepääsupiiranguga (AK) teave on välistes AI-teenustes keelatud. | Personal data (incl. health data) must not be entered into external AI services unless there is a contractual basis (DPA) AND an approved deployment (e.g., AWS Bedrock in an EU region). Model training on TEHIK data must be contractually excluded. Classified and access-restricted information is prohibited in external AI services. |
| **Logimine ja audit / Logging & audit** | AI-tööriistade kasutus tööandmetega toimub ainult auditeeritavate organisatsiooni kontode kaudu; API-integratsioonide päringud logitakse samadel alustel muude süsteemiliidestega (vt Logihaldus) | AI tool usage with work data only through auditable organization accounts; API integration requests are logged on the same basis as other system interfaces (see Log management) |
| **Vastavus / Compliance** | Kõrge riskiga kasutusjuhud (EL AI Act) ja isikuandmete töötlust hõlmavad kasutusjuhud (DPIA) tuleb enne kasutuselevõttu hinnata koos andmekaitsespetsialistiga ja kooskõlastada arhitektuurinõukogus | High-risk use cases (EU AI Act) and use cases involving personal data (DPIA) must be assessed with the data protection specialist and approved by the architectural council before adoption |
