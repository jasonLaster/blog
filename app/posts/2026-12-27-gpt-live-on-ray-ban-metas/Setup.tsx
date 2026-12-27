import styles from "./setup.module.css";

export default function Setup() {
  return (
    <figure className="my-7">
      <div
        className={styles.diagram}
        role="img"
        aria-label="Xcode on a Mac installs Glasses Live on the iPhone. During a session, the glasses send video and your voice through the iPhone to GPT-Live. Its spoken reply returns through the iPhone to the glasses."
      >
        <div className={styles.install}>
          <svg viewBox="0 0 44 30" width="36" fill="none" stroke="currentColor" strokeWidth="1.7">
            <rect x="5" y="2" width="34" height="23" rx="3" />
            <path d="M1 26h42l-3 2H4zM19 10l-4 4 4 4m6-8 4 4-4 4" />
          </svg>
          Mac + Xcode
        </div>
        <div className={styles.download}>
          <svg width="12" height="34" stroke="currentColor" fill="none" strokeWidth="1.5">
            <path d="M6 0v31" strokeDasharray="3 3" />
            <path d="M1 26l5 5 5-5" />
          </svg>
          <span>Install app</span>
        </div>
        <svg viewBox="0 0 540 102" width="100%" fill="none" aria-hidden="true">
          <defs>
            <linearGradient id="lens" x2=".5" y2="1">
              <stop stopColor="#6a6191" />
              <stop offset="1" stopColor="#16132b" />
            </linearGradient>
            <linearGradient id="voice">
              <stop stopColor="#a690ff" />
              <stop offset=".5" stopColor="#f7a9d7" />
              <stop offset="1" stopColor="#ffc38a" />
            </linearGradient>
            <g id="connection" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
              <path d="M0 39h78m-7-7 7 7-7 7" stroke="#c5b3ff" />
              <path d="M78 64H0m7-7-7 7 7 7" stroke="#ffb885" />
            </g>
          </defs>

          {/* Camera and speakers */}
          <g stroke="#f4efff" strokeWidth="3.6" strokeLinejoin="round">
            <path d="M29 35Q60 29 82 37Q90 40 98 37Q120 29 151 35L150 44C143 47 146 74 127 74C97 76 100 48 94 48H86C80 48 83 76 53 74C34 74 37 47 30 44Z" fill="#1d1933" />
            <path d="M43 43Q60 39 77 44Q76 67 58 67Q44 68 43 43ZM137 43Q120 39 103 44Q104 67 122 67Q136 68 137 43Z" fill="url(#lens)" strokeWidth="1.5" />
            <circle cx="36" cy="40" r="2.4" strokeWidth="1.4" />
            <circle cx="144" cy="40" r="1.6" fill="white" stroke="none" />
          </g>
          <use href="#connection" x="160" />

          {/* Glasses Live on iPhone */}
          <rect x="244" y="2" width="52" height="98" rx="12" fill="#090815" stroke="#efeaff" strokeWidth="3" />
          <rect x="261" y="9" width="18" height="4" rx="2" fill="#5a546e" />
          <image href="/glasses-live/icon.png" x="248" y="29" width="44" height="44" />
          <path d="M261 93h18" stroke="white" strokeWidth="2" strokeLinecap="round" />
          <use href="#connection" x="302" />

          {/* GPT-Live */}
          <circle cx="450" cy="51" r="43" fill="#28203f" stroke="url(#voice)" strokeWidth="2" />
          <g stroke="url(#voice)" strokeWidth="5" strokeLinecap="round">
            <path d="M422 48v6m7-15v24m7-35v46m7-36v26m7-31v36m7-45v54m7-37v20m7-25v30m7-18v6" />
          </g>
        </svg>
        <div className={styles.labels}>
          <span>Ray-Ban Meta<small>Glasses</small></span>
          <span>Glasses Live<small>iPhone</small></span>
          <span>GPT-Live<small>OpenAI</small></span>
        </div>
        <div className={styles.legend}>
          <span>→ Video + your voice</span>
          <span>← Spoken reply</span>
        </div>
      </div>
      <figcaption className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">
        The Mac is just for installation. The glasses use Wi-Fi for video and
        Bluetooth for audio. The iPhone talks to GPT-Live over WebRTC.
      </figcaption>
    </figure>
  );
}
