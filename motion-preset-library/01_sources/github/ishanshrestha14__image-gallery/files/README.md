# Web Animation Gallery

A stunning interactive 3D image gallery built with HTML, CSS, and JavaScript using GSAP animations. This project features a circular image carousel with smooth parallax effects, interactive hover animations, and dynamic text splitting animations.

## ✨ Features

- **3D Circular Gallery**: Images arranged in a perfect circle with smooth 3D transformations
- **Interactive Parallax**: Mouse movement creates dynamic 3D parallax effects
- **Hover Animations**: Cards respond to mouse proximity with scale and rotation effects
- **Click to Preview**: Click any image to enter a full-screen preview mode
- **Text Animations**: Dynamic text splitting and staggered word animations using GSAP SplitText
- **Responsive Design**: Optimized for desktop and mobile devices
- **Smooth Performance**: Optimized animations with requestAnimationFrame and lerp interpolation

## 🛠️ Technologies Used

- **HTML5**: Semantic markup structure
- **CSS3**: Modern styling with 3D transforms and animations
- **JavaScript (ES6+)**: Interactive functionality and animations
- **GSAP (GreenSock)**: Professional-grade animation library
- **GSAP SplitText**: Text splitting and animation plugin

## 📦 Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/Pin3appl3ishan/image-gallery.git
   cd image-gallery
   ```

2. **Install dependencies**

   ```bash
   npm install
   ```

3. **Start the development server**

   ```bash
   npm run dev
   ```

4. **Open your browser**
   Navigate to `http://localhost:5173`

## 🎮 Usage

### Basic Interaction

- **Mouse Movement**: Move your mouse around the screen to see the 3D parallax effect
- **Hover**: Hover over images to see them scale and rotate
- **Click**: Click any image to enter preview mode
- **Exit Preview**: Click anywhere to return to the gallery view

### Adding Your Own Images

1. **Place images in the `public/images/` folder**

   - Supported formats: JPG, PNG, WebP
   - Recommended size: 45x60 pixels (or similar aspect ratio)
   - Name them numerically: `1.jpg`, `2.jpg`, `3.jpg`, etc.

2. **Update the collection in `collection.js`**
   ```javascript
   const collection = [
     { title: "Your Image Title", img: "/images/1.jpg" },
     { title: "Another Image", img: "/images/2.jpg" },
     // Add more images...
   ];
   ```

## 📁 Project Structure

```
web-anim/
├── public/
│   └── images/          # Image assets (1.jpg to 24.jpg)
├── index.html           # Main HTML file
├── styles.css           # CSS styles and animations
├── script.js            # Main JavaScript functionality
├── collection.js        # Image collection data
├── package.json         # Dependencies and scripts
└── README.md           # This file
```

## ⚙️ Configuration

### Animation Settings

You can customize the animation behavior by modifying the `config` object in `script.js`:

```javascript
const config = {
  imageCount: 24, // Number of images to display
  radius: 275, // Radius of the circular arrangement
  sensitivity: 500, // Mouse sensitivity for hover effects
  effectFalloff: 250, // Distance for hover effect falloff
  cardMoveAmount: 50, // Amount cards move on hover
  lerpFactor: 0.06, // Animation smoothness (lower = smoother)
  isMobile: window.innerWidth < 1000, // Mobile detection
};
```

### Styling Customization

- **Colors**: Modify CSS custom properties in `styles.css`
- **Layout**: Adjust gallery size, card dimensions, and positioning
- **Animations**: Customize timing, easing, and effects

## 🎨 Customization

### Changing Colors

```css
body {
  background-color: #e3d3db; /* Main background */
}

.card {
  /* Card styling */
}

.title-container p {
  color: #1f1f1f; /* Text color */
}
```

### Adjusting Gallery Size

```css
.gallery {
  width: 600px; /* Gallery width */
  height: 600px; /* Gallery height */
}

.card {
  width: 45px; /* Card width */
  height: 60px; /* Card height */
}
```

## 📱 Responsive Design

The gallery automatically adapts to different screen sizes:

- **Desktop**: Full 3D effects and interactions
- **Tablet**: Reduced scale and simplified effects
- **Mobile**: Touch-friendly interactions with optimized performance

## Contribution

This was created just as hobby so I don't wanna get involved further. You can clone and make tweaks as you wish.

## 🙏 Acknowledgments

- **GSAP Team**: For the amazing animation library
- **Pexels**: For the beautiful stock images
- **GreenSock Community**: For inspiration and support

<p align="center">**Made with ❤️ and GSAP**</p>
