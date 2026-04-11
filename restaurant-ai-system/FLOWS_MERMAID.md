# A2A Flow Diagrams (Mermaid)

Copy these into [Mermaid Live Editor](https://mermaid.live) or GitHub to render as images.

## Flow 1: Show Menu

```mermaid
graph TD
    User[👤 User<br/>Streamlit] -->|"Show me the menu"| Host[🤖 Host Agent<br/>LangChain Router<br/>Port 9000<br/><br/>Detect: show_menu]
    Host -->|A2A<br/>HTTP/JSON| Menu[📋 Menu Agent<br/>LangGraph<br/>Port 9001<br/><br/>• Search items<br/>• AI recommend]
    Menu -->|Response| Result[👤 User<br/>Streamlit<br/><br/>✅ Menu items<br/>🌟 AI suggestions]
    
    style Host fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#000
    style Menu fill:#95E1D3,stroke:#333,stroke-width:2px,color:#000
    style User fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
    style Result fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
```

## Flow 2: Check Stock

```mermaid
graph TD
    User[👤 User<br/>Streamlit] -->|"Do you have<br/>60 burgers?"| Host[🤖 Host Agent<br/>LangChain Router<br/>Port 9000<br/><br/>Detect: check_stock<br/>Extract: burger × 60]
    Host -->|A2A<br/>HTTP/JSON| Menu[📋 Menu Agent<br/>LangGraph<br/>Port 9001<br/><br/>• Find item<br/>• Get price]
    Host -->|A2A<br/>HTTP/JSON| Inv[📦 Inventory Agent<br/>CrewAI<br/>Port 9002<br/><br/>• Stock Checker<br/>• Alternative Agent]
    Menu -->|Cheeseburger<br/>$9.99| Host2[🤖 Host Agent<br/><br/>Merge responses]
    Inv -->|20/60 available<br/>+ AI suggestions| Host2
    Host2 -->|Combined result| Result[👤 User<br/>Streamlit<br/><br/>✗ Only 20 available<br/>💡 AI alternatives]
    
    style Host fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#000
    style Host2 fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#000
    style Menu fill:#95E1D3,stroke:#333,stroke-width:2px,color:#000
    style Inv fill:#FF6B6B,stroke:#333,stroke-width:2px,color:#fff
    style User fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
    style Result fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
```

## Flow 3: Calculate Price

```mermaid
graph TD
    User[👤 User<br/>Streamlit] -->|"How much for<br/>3 burgers and 2 cokes?"| Host[🤖 Host Agent<br/>LangChain Router<br/>Port 9000<br/><br/>Detect: calculate_price<br/>Extract: burger×3, coke×2]
    Host -->|A2A<br/>HTTP/JSON| Menu[📋 Menu Agent<br/>LangGraph<br/>Port 9001<br/><br/>• Find items<br/>• Get prices]
    Host -->|A2A<br/>HTTP/JSON| Price[💰 Pricing Agent<br/>LangChain<br/>Port 9003<br/><br/>• Calculate total<br/>• Apply discounts<br/>• Add tax<br/>• AI explanation]
    Menu -->|Items + Prices| Host2[🤖 Host Agent<br/><br/>Merge responses]
    Price -->|Total + breakdown| Host2
    Host2 -->|Combined result| Result[👤 User<br/>Streamlit<br/><br/>📝 Order items<br/>💰 $35.81 total<br/>💬 AI explanation]
    
    style Host fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#000
    style Host2 fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#000
    style Menu fill:#95E1D3,stroke:#333,stroke-width:2px,color:#000
    style Price fill:#95E1D3,stroke:#333,stroke-width:2px,color:#000
    style User fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
    style Result fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
```

## All 3 Flows Combined

```mermaid
graph TB
    subgraph Flow1[Flow 1: Show Menu]
        U1[👤 User] --> H1[🤖 Host] --> M1[📋 Menu] --> R1[👤 Result]
    end
    
    subgraph Flow2[Flow 2: Check Stock]
        U2[👤 User] --> H2[🤖 Host]
        H2 --> M2[📋 Menu]
        H2 --> I2[📦 Inventory]
        M2 --> H2B[🤖 Host<br/>Merge]
        I2 --> H2B --> R2[👤 Result]
    end
    
    subgraph Flow3[Flow 3: Calculate Price]
        U3[👤 User] --> H3[🤖 Host]
        H3 --> M3[📋 Menu]
        H3 --> P3[💰 Pricing]
        M3 --> H3B[🤖 Host<br/>Merge]
        P3 --> H3B --> R3[👤 Result]
    end
    
    style Flow1 fill:#E8F8F5,stroke:#1ABC9C,stroke-width:3px
    style Flow2 fill:#FEF5E7,stroke:#F39C12,stroke-width:3px
    style Flow3 fill:#F4ECF7,stroke:#9B59B6,stroke-width:3px
```

## Simple Overview Diagram

```mermaid
graph LR
    User[👤 User<br/>Streamlit] <-->|Query +<br/>Response| Host[🤖 Host Agent<br/>LangChain Router<br/><br/>Intent Detection<br/>Dynamic Routing]
    
    Host <-->|A2A<br/>Protocol| Menu[📋 Menu Agent<br/>LangGraph]
    Host <-->|A2A<br/>Protocol| Inv[📦 Inventory Agent<br/>CrewAI]
    Host <-->|A2A<br/>Protocol| Price[💰 Pricing Agent<br/>LangChain]
    
    style Host fill:#4ECDC4,stroke:#333,stroke-width:3px,color:#000
    style Menu fill:#95E1D3,stroke:#333,stroke-width:2px,color:#000
    style Inv fill:#FF6B6B,stroke:#333,stroke-width:2px,color:#fff
    style Price fill:#95E1D3,stroke:#333,stroke-width:2px,color:#000
    style User fill:#FFE66D,stroke:#333,stroke-width:2px,color:#000
```

---

## How to Use These Diagrams

### Option 1: GitHub Markdown (Automatic Rendering)
- GitHub automatically renders Mermaid diagrams in markdown files
- Just view the file on GitHub and diagrams will appear as images

### Option 2: Mermaid Live Editor
1. Go to https://mermaid.live
2. Copy any diagram code above
3. Paste into editor
4. Export as PNG/SVG

### Option 3: VS Code Extension
1. Install "Markdown Preview Mermaid Support" extension
2. Open this file in VS Code
3. Use Markdown preview to see diagrams

### Option 4: Documentation Sites
- Works with: GitBook, Docusaurus, MkDocs, etc.
- Most modern documentation tools support Mermaid

---

## Color Legend

- **🟦 Cyan (#4ECDC4)**: Host Agent (Router/Coordinator)
- **🟩 Light Green (#95E1D3)**: LangGraph/LangChain Agents
- **🟥 Red (#FF6B6B)**: CrewAI Agents
- **🟨 Yellow (#FFE66D)**: User Interface
