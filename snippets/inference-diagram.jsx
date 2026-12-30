import { Routes, Symbols } from "/snippets/inference-artwork.jsx"

const paths = {
  overview: {
    title: "One chat request",
    icon: "route",
    href: "/cloud/private-inference",
    text: "This example follows a verified chat with a NEAR AI model. With end-to-end encryption, only your app and the selected model node can read the prompt.",
    https:
      "HTTPS protects each connection. The Gateway can read the prompt and reply inside its TEE. Your app can still verify both deployments and check the response signature.",
  },
  attestation: {
    title: "Attestation",
    icon: "shield",
    href: "/cloud/verification/cloud-api/model-attestations",
    text: "The SDK checks the Gateway and model reports against hardware evidence. It can also compare both deployments with a signed catalog before trusting their keys.",
  },
  inference: {
    title: "Inference",
    icon: "route",
    href: "/cloud/guides/e2ee-chat-completions",
    text: "Your app encrypts the prompt with the verified model key. The Gateway routes the ciphertext. The proxy decrypts it inside the model node and encrypts the reply for your app.",
    https:
      "The Gateway decrypts the HTTPS request inside its TEE and forwards the prompt over a separate secure connection. All three environments can read the chat.",
  },
  response: {
    title: "Response",
    icon: "sign",
    href: "/cloud/verification/cloud-api/response-signatures",
    text: "The SDK uses the response ID to fetch a signature. It checks the exact request and reply bytes against a verified key and identifies the signer as the Gateway or the model service.",
  },
}

const nodes = {
  hardware: {
    title: "Hardware verification",
    icon: "cpu",
    text: "The SDK checks CPU evidence from Intel TDX or AMD SEV-SNP and GPU evidence from NVIDIA. These checks do not send your chat to the hardware vendors.",
  },
  golden: {
    title: "Golden Measurements",
    icon: "catalog",
    text: "This optional check compares both deployments with a signed catalog. A mismatch stops the request before your prompt leaves the app.",
  },
  reports: {
    title: "Attestation reports",
    icon: "report",
    text: "The Gateway returns its own report and relays reports from candidate model nodes. Your app can verify each one locally.",
  },
  modelReport: {
    title: "Model report",
    icon: "report",
    text: "Each model report links the service’s public keys to a hardware-protected deployment. The SDK verifies the report before using those keys.",
  },
  verify: {
    title: "Deployment",
    icon: "shield",
    text: "A trusted execution environment (TEE) protects code and data while they run. The SDK verifies the Gateway and model reports before sending the prompt.",
  },
  keys: {
    title: "Verified keys",
    icon: "shield",
    text: "The SDK uses a verified model key for encryption and keeps the signing keys to check the reply.",
    https:
      "The SDK can still use a verified model key for routing. It keeps the signing keys to check the reply.",
  },
  client: {
    title: "Inference SDK",
    icon: "app",
    text: "The SDK encrypts the request body in your app and decrypts the reply locally. It records the transmitted bytes for signature verification.",
    https:
      "The SDK sends the request over HTTPS and records the transmitted bytes. The Gateway can read the message where the HTTPS connection ends.",
  },
  send: {
    title: "Request",
    text: "Your app encrypts the prompt for the model before sending it over HTTPS. The Gateway can still read the model ID for routing.",
    https:
      "HTTPS protects the request on its way to the Gateway. Inside the Gateway TEE, the Cloud API can read the prompt.",
  },
  gateway: {
    title: "Cloud API",
    icon: "shield",
    text: "The Gateway checks your API key and routes the request. It sees the model ID, message sizes and timing. The prompt and reply stay encrypted.",
    https: "The Gateway checks your API key and routes the request. It can read the chat inside its TEE.",
  },
  routing: {
    title: "Model routing",
    text: "The Gateway uses the model ID and the selected model key to route this request to a matching replica.",
  },
  replicas: {
    title: "Other replicas",
    icon: "stack",
    text: "Several nodes can serve the same model. The dotted line shows the other candidates. In this example, only the selected node receives the chat.",
  },
  proxy: {
    title: "Inference proxy",
    text: "The proxy decrypts the prompt inside the model node, passes it to the inference engine and encrypts the reply before it leaves the node.",
    https:
      "Inside the model node, the proxy hands the prompt to the inference engine and returns its reply through the Gateway.",
  },
  engine: {
    title: "Inference engine",
    icon: "cpu",
    text: "The inference engine processes the prompt on the GPU. Intel TDX or AMD SEV-SNP protects the virtual machine. NVIDIA Confidential Computing protects the GPU workload.",
  },
  returned: {
    title: "Model reply",
    text: "The model proxy encrypts the result for your app. The Gateway forwards that encrypted reply and can still see usage metadata.",
    https:
      "The model service returns its reply to the Gateway. The Gateway forwards the reply to your app over HTTPS.",
  },
  reply: {
    title: "Reply to the app",
    text: "Your app receives the encrypted reply and decrypts it locally. The SDK retains the transmitted bytes so it can check what was signed.",
    https:
      "Your app receives the reply over HTTPS. The SDK retains the exact request and reply bytes for signature verification.",
  },
  receipt: {
    title: "Local receipt",
    icon: "report",
    text: "The SDK records the response ID and the exact request and reply bytes locally. For a streaming chat, it finishes the receipt when the stream ends.",
  },
  signature: {
    title: "Response signature",
    icon: "sign",
    text: "Your app uses the response ID to fetch a signature from the Gateway. Either the Gateway or the model service can be the signer.",
  },
  check: {
    title: "Signer identity",
    icon: "sign",
    text: "The SDK verifies the signature against the receipt using the signer’s verified key. To confirm that the model service signed the reply, require a model signature.",
  },
}

const stages = ["attestation", "inference", "response"]
const example = "“Term: 1 year”"

const Icon = ({ name }) => (
  <svg className="icon" aria-hidden="true">
    <use href={"#inference-" + name} />
  </svg>
)

const Illustration = ({ name }) => (
  <svg className="art" aria-hidden="true">
    <use href={"#inference-" + name} width="100%" height="100%" />
  </svg>
)

function diagramLink(path, encrypted) {
  const query = new URLSearchParams()
  if (path !== "overview") query.set("focus", path)
  if (!encrypted) query.set("e2ee", "off")
  return "/cloud/architecture" + (query.size ? "?" + query : "")
}

export const InferenceDiagram = () => {
  const [pinned, setPinned] = useState("overview")
  const [preview, setPreview] = useState(null)
  const [selected, setSelected] = useState(null)
  const [hover, setHover] = useState(null)
  const [encrypted, setEncrypted] = useState(true)
  const [expanded, setExpanded] = useState(false)
  const dialog = useRef(null)
  const page = useRef(null)
  const expandButton = useRef(null)
  const selectedButton = useRef(null)
  const path = preview || pinned
  const current = preview ? null : selected || hover
  const detail = current ? nodes[current] : paths[path]

  useEffect(() => {
    if (expanded) dialog.current.showModal()
    else if (page.current.style.height) {
      page.current.style.height = ""
      expandButton.current.focus({ preventScroll: true })
    }
  }, [expanded])

  function expand() {
    // Keep the article at the same scroll position while the diagram is in the dialog.
    page.current.style.height = page.current.offsetHeight + "px"
    setExpanded(true)
  }

  useEffect(() => {
    const query = new URLSearchParams(window.location.search)
    const focus = query.get("focus")
    if (stages.includes(focus)) setPinned(focus)
    setEncrypted(query.get("e2ee") !== "off")
  }, [])

  function setView(nextPath, secure) {
    setPinned(nextPath)
    setEncrypted(secure)
    window.history.replaceState(window.history.state, "", diagramLink(nextPath, secure))
  }

  function highlight(stage) {
    setView(pinned === stage ? "overview" : stage, encrypted)
    setPreview(null)
    setSelected(null)
    setHover(null)
  }

  function muted(visibleIn) {
    return path !== "overview" && !visibleIn.includes(path)
  }

  const related = new Set()
  function link(kind, visibleIn, endpoints) {
    if (endpoints.includes(current)) {
      for (const endpoint of endpoints) related.add(endpoint)
      return kind + " hot"
    }
    return muted(visibleIn) ? kind + " muted" : kind
  }

  const links = {
    trust: link("proof", ["attestation"], ["hardware", "golden", "verify"]),
    reports: link("proof", ["attestation"], ["reports", "verify", "gateway"]),
    modelReport: link("proof", ["attestation"], ["modelReport", "gateway", "proxy", "engine"]),
    send: link("request", ["inference"], ["client", "gateway", "send"]),
    reply: link("reply", ["inference", "response"], ["client", "gateway", "reply", "receipt"]),
    routing: link("request", ["inference"], ["gateway", "proxy", "routing"]),
    returned: link("reply", ["inference", "response"], ["gateway", "proxy", "returned"]),
    signature: link("signature", ["response"], ["gateway", "signature", "check"]),
    replicas: link("inactive", ["inference"], ["gateway", "replicas"]),
  }

  function node(id, classes, visibleIn = stages) {
    const active = current === id
    const dim = muted(visibleIn) && !active && !related.has(id)
    return {
      type: "button",
      className: classes + (active ? " hot" : "") + (dim ? " muted" : ""),
      "aria-pressed": selected === id,
      "aria-controls": "inference-explanation",
      ref: selected === id ? selectedButton : null,
      onPointerMove: (event) => {
        if (event.pointerType === "mouse" && !selected && hover !== id) setHover(id)
      },
      onPointerLeave: () => setHover(null),
      onClick: () => {
        setHover(null)
        setSelected(selected === id ? null : id)
      },
    }
  }

  function clearSelection() {
    selectedButton.current?.focus({ preventScroll: true })
    setSelected(null)
  }

  const showDetail = selected && !preview
  const inferenceClass = muted(["inference"]) ? " muted" : ""

  const diagram = (
    <div className="inference-container not-prose">
      <div
        className={"inference-map" + (encrypted ? " encrypted" : "")}
        onClick={(event) => {
          if (selected && !event.target.closest("button, a, label")) setSelected(null)
        }}
        onKeyDown={(event) => {
          if (event.key !== "Escape" || expanded) return
          if (selected) clearSelection()
          else highlight("overview")
        }}
      >
        <Symbols />
        {expanded && (
          <header className="masthead">
            <h1>Private Inference</h1>
            <span className="endpoint">
              <b>POST</b>/v1/chat/completions
            </span>
            <div className="actions">
              <button
                type="button"
                onClick={() => dialog.current.close()}
                aria-label="Exit full screen"
                title="Exit full screen"
                autoFocus
              >
                <Icon name="close" />
              </button>
            </div>
          </header>
        )}

        <div className="toolbar">
          <div className="modes" role="group" aria-label="Highlight a path">
            {stages.map((stage) => (
              <button
                type="button"
                key={stage}
                aria-pressed={stage === pinned}
                className={stage === preview ? "preview" : ""}
                onPointerEnter={(event) => {
                  if (event.pointerType === "mouse") setPreview(stage)
                }}
                onPointerLeave={() => setPreview(null)}
                onClick={() => highlight(stage)}
              >
                {paths[stage].title}
              </button>
            ))}
          </div>
          <div className="actions">
            <label className="switch">
              <span className="wide">End-to-end encryption</span>
              <span className="compact">E2EE</span>
              <input
                type="checkbox"
                role="switch"
                aria-label="End-to-end encryption"
                checked={encrypted}
                onChange={(event) => setView(pinned, event.target.checked)}
              />
              <span className="track" aria-hidden="true" />
            </label>
            {!expanded && (
              <button
                type="button"
                ref={expandButton}
                onClick={expand}
                title="Full screen"
                aria-label="Full screen"
                aria-haspopup="dialog"
              >
                <Icon name="expand" />
              </button>
            )}
          </div>
        </div>

        <section className="diagram" data-mode={path} aria-label="A verified chat with a NEAR AI model">
          <Routes links={links} />

          <button {...node("hardware", "trust hardware row", ["attestation"])}>
            <Icon name="cpu" />
            <span>
              <b>Hardware verification</b>
              <small>Intel · AMD · NVIDIA</small>
            </span>
          </button>
          <button {...node("golden", "trust golden row", ["attestation"])}>
            <Icon name="catalog" />
            <span>
              <b>Golden Measurements</b>
              <small>Signed catalog · optional</small>
            </span>
          </button>
          <button {...node("reports", "tag reports", ["attestation"])}>
            <span className="deskOnly">Attestation reports</span>
            <span className="mobileOnly">Reports</span>
          </button>
          <button {...node("modelReport", "tag fromModel", ["attestation"])}>Model report</button>

          <section className="scope device">
            <h2 className="line">
              <Icon name="app" />
              Your app
            </h2>
            <button {...node("verify", "node verify", ["attestation", "response"])}>
              <Icon name="shield" />
              <span>Verify deployment</span>
            </button>
            <button {...node("keys", "flow keys")}>
              <Icon name="down" />
              <span className="deskOnly">Verified keys</span>
              <span className="mobileOnly">Keys</span>
            </button>
            <div className="client">
              <h2 className={muted(["inference", "response"]) ? "line muted" : "line"}>Inference SDK</h2>
              <button {...node("client", "entity", ["inference", "response"])} aria-label="Inference SDK">
                <Illustration name="laptop" />
                <span className="deskOnly">{encrypted ? "Encrypt & decrypt" : "Send & receive"}</span>
                <span className="mobileOnly">Inference SDK</span>
              </button>
              <div className={"sample" + inferenceClass}>
                <Icon name="eye" />
                {example}
              </div>
            </div>
            <button {...node("receipt", "flow receipt", ["inference", "response"])}>
              <Icon name="down" />
              Receipt
            </button>
            <button {...node("check", "node check", ["response"])}>
              <Icon name="sign" />
              <span>Verify response</span>
            </button>
          </section>

          <div className="trip inbound">
            <button {...node("send", "request", ["inference"])}>
              {encrypted && <Icon name="lock" />}Request
            </button>
            <button {...node("reply", "reply", ["inference", "response"])} aria-label="Reply to the app">
              Reply
            </button>
          </div>
          <section className="scope gateway">
            <h2 className="line">
              <Icon name="shield" />
              Gateway TEE
            </h2>
            <button {...node("gateway", "entity")} aria-label="Cloud API, authentication and routing">
              <Illustration name="rack" />
              <span>Cloud API</span>
            </button>
            <div className={"sample" + inferenceClass}>
              <Icon name={encrypted ? "lock" : "eye"} />
              <span>{encrypted ? "Encrypted prompt" : example}</span>
            </div>
          </section>
          <div className="trip outbound">
            <button {...node("routing", "request", ["inference"])}>
              <span className="deskOnly">Model routing</span>
              <span className="mobileOnly">Route</span>
            </button>
            <button
              {...node("returned", "reply", ["inference", "response"])}
              aria-label="Reply to the Gateway"
            >
              Reply
            </button>
          </div>

          <section className="scope model">
            <h2 className="line">
              <Icon name="shield" />
              Model node TEE
            </h2>
            <div className="internals">
              <button {...node("proxy", "entity")}>
                <Illustration name="proxy" />
                <span>Inference proxy</span>
              </button>
              <div className={"mini" + inferenceClass} aria-hidden="true">
                <Icon name="next" />
                <Icon name="next" />
              </div>
              <button {...node("engine", "entity", ["attestation", "inference"])}>
                <Illustration name="chip" />
                <span>Engine + GPU</span>
              </button>
            </div>
            <div className={"sample" + inferenceClass}>
              <Icon name="eye" />
              {example}
            </div>
          </section>
          <button {...node("signature", "tag signed", ["response"])}>
            <span className="deskOnly">Signature by ID</span>
            <span className="mobileOnly">Signature</span>
          </button>
          <button {...node("replicas", "replicas row", ["inference"])}>
            <Icon name="stack" />
            <span>
              <b>Other replicas</b>
              <small>Same model · not selected</small>
            </span>
          </button>
        </section>

        <aside className="info" aria-label="Diagram details">
          <div className="detailTitle">
            <Icon name={detail.icon || "route"} />
            {detail.title}
          </div>
          <p id="inference-explanation" aria-live="polite">
            {!encrypted && detail.https ? detail.https : detail.text}
          </p>
          {showDetail ? (
            <button type="button" className="clear" aria-label="Clear selection" onClick={clearSelection}>
              <Icon name="close" />
            </button>
          ) : (
            !current && (
              <a className="jump" href={paths[path].href} target="_blank" rel="noopener">
                Read docs <Icon name="external" />
              </a>
            )
          )}
        </aside>
      </div>
    </div>
  )

  return (
    <div ref={page} className="inference-viewer">
      {expanded ? (
        <dialog
          ref={dialog}
          className="inference-dialog"
          aria-label="Private inference architecture"
          onClose={() => setExpanded(false)}
        >
          {diagram}
        </dialog>
      ) : (
        diagram
      )}
    </div>
  )
}
