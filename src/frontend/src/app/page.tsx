"use client";
import Link from "next/link";
import { useState } from "react";

const calculatorGroups = [
  {name:"Solution Chemistry", count:9, tools:"Molarity · Molality · Normality · Dilution · Percentage concentration · Mole fraction · PPM/PPB · Mass concentration · Solution preparation"},
  {name:"Acid-Base Chemistry", count:7, tools:"pH · pOH · Hydrogen-ion concentration · Hydroxide-ion concentration · Strong/weak acid-base · Buffer preparation"},
  {name:"Stoichiometry", count:8, tools:"Molecular weight · Mole conversions · Limiting reagent · Excess reagent · Theoretical yield · Percentage yield · Equation balancing · Mass-to-mass"},
  {name:"Titration", count:7, tools:"Acid-base titration · Molarity · Normality · Equivalent weight · Endpoint analysis · Titration curve · Unknown concentration"},
];

export default function Home() {
  const [menuOpen, setMenuOpen] = useState(false);
  return (
    <main className="min-h-screen bg-[radial-gradient(ellipse_at_top_right,_rgba(20,184,166,0.12),_transparent_38%),linear-gradient(180deg,#f8fbff_0%,#f1f6fa_100%)] text-slate-900 md:pl-64">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r border-slate-200/80 bg-white/90 px-5 py-7 shadow-[8px_0_30px_rgba(15,45,65,0.04)] backdrop-blur-xl md:flex">
        <Link href="/" className="text-2xl font-black tracking-tight text-slate-950">Chem<span className="text-teal-600">Verse</span><span className="ml-1 align-top text-[10px] font-bold text-slate-400">™</span></Link>
        <p className="mt-2 text-xs leading-5 text-slate-500">Explore chemistry. Discover possibilities.</p>
        <div className="mt-8 rounded-2xl bg-gradient-to-br from-slate-900 via-teal-900 to-teal-700 p-4 text-white shadow-lg">
          <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-teal-200">Your science hub</p>
          <p className="mt-2 text-sm font-semibold leading-5">From chemical concepts to computational discovery.</p>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/20"><div className="h-full w-4/5 rounded-full bg-teal-300"/></div>
          <p className="mt-1 text-[10px] text-teal-100">Five integrated workspaces</p>
        </div>
        <nav className="mt-9 space-y-2" aria-label="Main navigation">
          <a href="#home" className="flex items-center gap-3 rounded-xl bg-teal-50 px-4 py-3 font-semibold text-teal-900 ring-1 ring-teal-100 transition hover:bg-teal-100"><span className="text-lg">⌂</span><span>Home</span></a>
          <a href="#about" className="flex items-center gap-3 rounded-xl px-4 py-3 font-medium text-slate-600 transition hover:bg-slate-100 hover:text-teal-800"><span className="text-lg">ⓘ</span><span>About</span></a>
          <a href="#connect" className="flex items-center gap-3 rounded-xl px-4 py-3 font-medium text-slate-600 transition hover:bg-slate-100 hover:text-teal-800"><span className="text-lg">✉</span><span>Let’s Connect</span></a>
        </nav>
        <div className="mt-auto rounded-2xl border border-teal-100 bg-gradient-to-br from-teal-50 to-white p-4"><p className="text-xs font-bold uppercase tracking-wider text-teal-800">Questions or ideas?</p><p className="mt-1 text-xs leading-5 text-slate-500">Get in touch for feedback and research collaboration.</p><a href="mailto:researchwithaniqa@gmail.com" className="mt-2 block break-all text-xs font-bold text-teal-800 hover:underline">researchwithaniqa@gmail.com</a></div>
      </aside>
      <div className="border-b border-slate-200 bg-white px-5 py-3 md:hidden">
        <div className="flex items-center justify-between"><Link href="/" className="text-xl font-bold">Chem<span className="text-teal-700">Verse</span></Link><button type="button" aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)} className="rounded-lg border border-slate-200 px-3 py-2 text-sm font-semibold">{menuOpen ? "Close" : "Menu"} ☰</button></div>
        {menuOpen && <nav className="mt-3 grid gap-1" aria-label="Mobile navigation"><a onClick={() => setMenuOpen(false)} href="#home" className="rounded-lg px-3 py-2 hover:bg-slate-100">Home</a><a onClick={() => setMenuOpen(false)} href="#about" className="rounded-lg px-3 py-2 hover:bg-slate-100">About</a><a onClick={() => setMenuOpen(false)} href="#connect" className="rounded-lg px-3 py-2 hover:bg-slate-100">Let’s Connect</a></nav>}
      </div>
      <header id="home" className="sticky top-0 z-30 border-b border-white/70 bg-white/75 shadow-sm backdrop-blur-xl scroll-mt-6">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <Link href="/" className="text-xl font-black tracking-tight text-slate-950 md:hidden">Chem<span className="text-teal-600">Verse</span></Link>
          <span className="hidden text-xs font-bold uppercase tracking-[0.2em] text-slate-500 md:block">Transform Chemistry from Laboratory to Technology</span>
          <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-emerald-500 shadow-[0_0_0_4px_rgba(16,185,129,0.12)]"/><span className="text-xs font-semibold text-slate-600">Scientific workspaces</span></div>
        </div>
      </header>
      <section className="mx-auto max-w-7xl px-6 pb-10 pt-10 sm:pt-14">
        <div className="relative isolate overflow-hidden rounded-[2rem] bg-gradient-to-br from-[#071f35] via-[#0b4558] to-[#087f80] px-7 py-10 text-white shadow-[0_24px_70px_rgba(8,55,72,0.22)] sm:px-12 sm:py-14">
          <div className="pointer-events-none absolute -right-20 -top-28 -z-10 h-80 w-80 rounded-full border border-white/15 shadow-[0_0_0_35px_rgba(255,255,255,0.035),0_0_0_75px_rgba(255,255,255,0.025)]"/>
          <div className="pointer-events-none absolute bottom-[-7rem] right-[25%] -z-10 h-64 w-64 rounded-full bg-teal-300/10 blur-3xl"/>
          <div className="max-w-4xl">
            <span className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-[11px] font-bold uppercase tracking-[0.2em] text-teal-100"><span className="h-1.5 w-1.5 rounded-full bg-teal-300"/> Interactive scientific platform</span>
            <h1 className="mt-6 max-w-4xl text-4xl font-black leading-[1.08] tracking-tight sm:text-6xl">Explore chemistry.<br/><span className="bg-gradient-to-r from-teal-200 to-cyan-100 bg-clip-text text-transparent">Create. Analyze. Discover.</span></h1>
            <p className="mt-6 max-w-2xl text-base leading-8 text-slate-200 sm:text-lg">A connected environment for chemical calculations, experimental spectroscopy, molecular informatics, computational chemistry and visual learning.</p>
            <div className="mt-8 flex flex-wrap gap-3"><a href="#workspaces" className="rounded-xl bg-white px-5 py-3 text-sm font-bold text-slate-900 shadow-lg transition hover:-translate-y-0.5 hover:bg-teal-50">Explore workspaces <span aria-hidden="true">→</span></a><a href="#about" className="rounded-xl border border-white/30 bg-white/10 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/15">Discover ChemVerse</a></div>
          </div>
          <div className="mt-10 grid max-w-2xl grid-cols-3 gap-3 border-t border-white/15 pt-6">
            <div><p className="text-2xl font-black sm:text-3xl">05</p><p className="mt-1 text-[11px] font-medium text-teal-100 sm:text-xs">Workspaces</p></div>
            <div><p className="text-2xl font-black sm:text-3xl">31+</p><p className="mt-1 text-[11px] font-medium text-teal-100 sm:text-xs">Chemistry tools</p></div>
            <div><p className="text-2xl font-black sm:text-3xl">360°</p><p className="mt-1 text-[11px] font-medium text-teal-100 sm:text-xs">Chemistry exploration</p></div>
          </div>
        </div>
        <div id="workspaces" className="mt-12 flex flex-wrap items-end justify-between gap-3 scroll-mt-24"><div><p className="text-xs font-bold uppercase tracking-[0.2em] text-teal-700">Explore the platform</p><h2 className="mt-2 text-3xl font-black tracking-tight text-slate-950">Your chemistry workspaces</h2><p className="mt-2 text-sm text-slate-500">Choose a workspace and start exploring.</p></div><span className="rounded-full border border-teal-100 bg-white px-4 py-2 text-xs font-semibold text-teal-800 shadow-sm">Built for learning & research</span></div>
        <div className="mt-12 grid gap-6 lg:grid-cols-2 xl:grid-cols-3">
          <Link href="/calculators" className="group rounded-3xl border border-slate-200 bg-white p-8 shadow-sm transition hover:-translate-y-1 hover:border-teal-400 hover:shadow-lg">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-teal-50 text-3xl">⚗</div>
            <p className="mt-7 text-xs font-semibold uppercase tracking-widest text-teal-700">Workspace 01 · 31 tools</p>
            <h2 className="mt-2 text-3xl font-bold text-slate-950">Chemistry Calculators</h2>
            <p className="mt-3 text-base leading-7 text-slate-600">Access all existing calculators, arranged in their established category sequence with their current calculation engines and validated APIs.</p>
            <div className="mt-7 space-y-3">
              {calculatorGroups.map((group,index)=><div key={group.name} className="border-t border-slate-100 pt-3"><div className="flex items-center justify-between text-sm font-semibold"><span>{String(index+1).padStart(2,"0")} · {group.name}</span><span className="text-teal-700">{group.count} tools</span></div><p className="mt-1 text-xs leading-5 text-slate-500">{group.tools}</p></div>)}
            </div>
            <span className="mt-8 inline-flex items-center gap-2 font-semibold text-teal-800">Open Chemistry Calculators <span aria-hidden="true">→</span></span>
          </Link>
          <Link href="/molecular" className="group rounded-3xl border border-slate-200 bg-white p-8 shadow-sm transition hover:-translate-y-1 hover:border-violet-400 hover:shadow-lg">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-violet-50 text-3xl">⌬</div>
            <p className="mt-7 text-xs font-semibold uppercase tracking-widest text-violet-700">Workspace 03 · RDKit informatics</p>
            <h2 className="mt-2 text-3xl font-bold text-slate-950">Molecular Studio</h2>
            <p className="mt-3 text-base leading-7 text-slate-600">Generate 2D and 3D structures from SMILES and molecular files, calculate molecular descriptors, explore interactive 3D conformers, and inspect bond lengths, angles and dihedrals.</p>
            <div className="mt-7 grid grid-cols-2 gap-3">
              {["SMILES → 2D / 3D","SDF · MOL · MOL2","RDKit descriptors","3D conformer viewer","Molecular geometry","SDF / MOL export"].map(name=><span key={name} className="rounded-xl bg-violet-50 px-3 py-3 text-sm font-semibold text-violet-900">{name}</span>)}
            </div>
            <span className="mt-8 inline-flex items-center gap-2 font-semibold text-violet-800">Open Molecular Studio <span aria-hidden="true">→</span></span>
          </Link>
          <Link href="/computational" className="group rounded-3xl border border-slate-200 bg-white p-8 shadow-sm transition hover:-translate-y-1 hover:border-amber-400 hover:shadow-lg">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-50 text-3xl">⚛</div>
            <p className="mt-7 text-xs font-semibold uppercase tracking-widest text-amber-700">Workspace 04 · DFT & Gaussian</p>
            <h2 className="mt-2 text-3xl font-bold text-slate-950">Computational Chemistry Studio</h2>
            <p className="mt-3 text-base leading-7 text-slate-600">Prepare Gaussian input files from SMILES, process batch structures, parse Gaussian output, compare calculated properties and inspect orbital cube data.</p>
            <div className="mt-7 grid grid-cols-2 gap-3">
              {["SMILES → Gaussian","CSV / XLSX batches","Gaussian log parser","HOMO / LUMO","NLO response evidence","Cube-file workflow"].map(name=><span key={name} className="rounded-xl bg-amber-50 px-3 py-3 text-sm font-semibold text-amber-900">{name}</span>)}
            </div>
            <span className="mt-8 inline-flex items-center gap-2 font-semibold text-amber-800">Open Computational Chemistry Studio <span aria-hidden="true">→</span></span>
          </Link>
          <Link href="/spectroscopy" className="group rounded-3xl border border-slate-200 bg-white p-8 shadow-sm transition hover:-translate-y-1 hover:border-cyan-400 hover:shadow-lg">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-cyan-50 text-3xl">〰</div>
            <p className="mt-7 text-xs font-semibold uppercase tracking-widest text-cyan-700">Workspace 02 · 5 techniques</p>
            <h2 className="mt-2 text-3xl font-bold text-slate-950">Spectroscopy Studio</h2>
            <p className="mt-3 text-base leading-7 text-slate-600">Upload and inspect experimental spectral data, preprocess transparently, identify tentative peaks, compare spectra, and export publication-quality figures.</p>
            <div className="mt-7 grid grid-cols-2 gap-3 sm:grid-cols-3">
              {["UV-Visible","FTIR","Raman","Fluorescence","¹H / ¹³C NMR"].map((name)=><span key={name} className="rounded-xl bg-cyan-50 px-3 py-3 text-sm font-semibold text-cyan-900">{name}</span>)}
            </div>
            <span className="mt-8 inline-flex items-center gap-2 font-semibold text-cyan-800">Open Spectroscopy Studio <span aria-hidden="true">→</span></span>
          </Link>
          <Link href="/learning" className="group rounded-3xl border border-slate-200 bg-white p-8 shadow-sm transition hover:-translate-y-1 hover:border-emerald-400 hover:shadow-lg">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-3xl">🧪</div>
            <p className="mt-7 text-xs font-semibold uppercase tracking-widest text-emerald-700">Workspace 05 · Interactive education</p>
            <h2 className="mt-2 text-3xl font-bold text-slate-950">Interactive Chemistry Learning</h2>
            <p className="mt-3 text-base leading-7 text-slate-600">Explore atomic structure, bonding, VSEPR, physical chemistry simulations, organic mechanisms, stereochemistry and conceptual quizzes through visual learning activities.</p>
            <div className="mt-7 grid grid-cols-2 gap-3">
              {["118-element table","Quantum numbers","Bonding & VSEPR","Kinetics & titration","Organic mechanisms","Quizzes & notes"].map(name=><span key={name} className="rounded-xl bg-emerald-50 px-3 py-3 text-sm font-semibold text-emerald-900">{name}</span>)}
            </div>
            <span className="mt-8 inline-flex items-center gap-2 font-semibold text-emerald-800">Open Learning Workspace <span aria-hidden="true">→</span></span>
          </Link>
        </div>
        <section id="about" className="mt-16 scroll-mt-8 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm sm:p-10">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-teal-700">About ChemVerse</p>
          <h2 className="mt-3 text-3xl font-bold text-slate-950">One space to explore chemistry.</h2>
          <p className="mt-4 max-w-3xl text-base leading-8 text-slate-600">ChemVerse brings chemistry calculations, experimental spectroscopy, molecular informatics, computational chemistry workflows and visual learning together in one accessible scientific workspace. It is designed to support students, educators and researchers with practical tools for exploring chemical concepts and working with molecular and spectral data.</p>
          <div className="mt-7 grid gap-4 sm:grid-cols-3"><div className="rounded-2xl bg-teal-50 p-5"><b className="text-teal-950">Calculate</b><p className="mt-2 text-sm text-teal-900">Work through common chemistry calculations.</p></div><div className="rounded-2xl bg-cyan-50 p-5"><b className="text-cyan-950">Analyze</b><p className="mt-2 text-sm text-cyan-900">Explore spectra and molecular properties.</p></div><div className="rounded-2xl bg-violet-50 p-5"><b className="text-violet-950">Learn</b><p className="mt-2 text-sm text-violet-900">Understand chemistry through interactive activities.</p></div></div>
        </section>
      </section>
      <section id="connect" className="mx-auto mt-6 max-w-7xl scroll-mt-24 px-6 pb-12">
        <div className="overflow-hidden rounded-[2rem] bg-gradient-to-br from-[#09283f] via-[#104e60] to-[#087c7d] p-7 text-white shadow-[0_20px_60px_rgba(8,55,72,0.18)] sm:p-10">
          <div className="grid gap-8 lg:grid-cols-[1.1fr_1fr] lg:items-center">
            <div><p className="text-xs font-bold uppercase tracking-[0.22em] text-teal-200">Let’s connect</p><h2 className="mt-3 text-3xl font-black tracking-tight sm:text-4xl">Questions, ideas or research collaboration?</h2><p className="mt-4 max-w-xl text-sm leading-7 text-slate-200">I’d love to hear about your feedback, chemistry projects, research discussions and potential collaborations. Reach out through any of the channels below.</p><a href="mailto:researchwithaniqa@gmail.com?subject=ChemVerse%20enquiry" className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-bold text-slate-900 shadow-lg transition hover:-translate-y-0.5 hover:bg-teal-50">✉ Send an email <span aria-hidden="true">→</span></a><p className="mt-3 text-xs text-teal-100">researchwithaniqa@gmail.com</p></div>
            <div className="grid gap-3 sm:grid-cols-2">
              <a href="https://www.linkedin.com/in/aniqa-gohar-6640b1454/" target="_blank" rel="noopener noreferrer" className="group rounded-2xl border border-white/15 bg-white/10 p-5 transition hover:-translate-y-1 hover:bg-white/15"><div className="flex items-center justify-between"><span className="text-2xl font-black">in</span><span className="text-white/60 transition group-hover:translate-x-1">↗</span></div><p className="mt-4 font-bold">LinkedIn</p><p className="mt-1 text-xs text-slate-200">Professional profile & research</p></a>
              <a href="https://www.instagram.com/researchwith_aniqa/" target="_blank" rel="noopener noreferrer" className="group rounded-2xl border border-white/15 bg-white/10 p-5 transition hover:-translate-y-1 hover:bg-white/15"><div className="flex items-center justify-between"><span className="text-2xl">◎</span><span className="text-white/60 transition group-hover:translate-x-1">↗</span></div><p className="mt-4 font-bold">Instagram</p><p className="mt-1 text-xs text-slate-200">@researchwith_aniqa</p></a>
              <a href="https://github.com/aniqagohar62-prog" target="_blank" rel="noopener noreferrer" className="group rounded-2xl border border-white/15 bg-white/10 p-5 transition hover:-translate-y-1 hover:bg-white/15"><div className="flex items-center justify-between"><span className="text-2xl">⌘</span><span className="text-white/60 transition group-hover:translate-x-1">↗</span></div><p className="mt-4 font-bold">GitHub</p><p className="mt-1 text-xs text-slate-200">aniqagohar62-prog</p></a>
              <a href="mailto:researchwithaniqa@gmail.com" className="group rounded-2xl border border-white/15 bg-white/10 p-5 transition hover:-translate-y-1 hover:bg-white/15"><div className="flex items-center justify-between"><span className="text-2xl">✉</span><span className="text-white/60 transition group-hover:translate-x-1">↗</span></div><p className="mt-4 font-bold">Email</p><p className="mt-1 break-all text-xs text-slate-200">researchwithaniqa@gmail.com</p></a>
            </div>
          </div>
        </div>
        <div className="flex flex-col items-center justify-between gap-2 px-2 py-6 text-center text-xs text-slate-500 sm:flex-row sm:text-left"><p><span className="font-bold text-slate-700">ChemVerse</span> · Transform Chemistry from Laboratory to Technology.</p><p>Designed for chemistry learning, exploration and research.</p></div>
      </section>
    </main>
  );
}
