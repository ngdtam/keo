<script setup lang="ts">
import { computed } from 'vue'

export interface Props {
  variant?: 'mark' | 'lockup' | 'wordmark' | 'tile'
  size?: number | string
  monochrome?: boolean
  opticalSmall?: boolean
  active?: boolean
  intro?: boolean
  label?: string
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'mark',
  size: 24,
  monochrome: false,
  opticalSmall: true,
  active: false,
  intro: false,
  label: 'Kéo',
})

const numericSize = computed(() =>
  typeof props.size === 'number' ? props.size : Number.parseFloat(props.size) || 24,
)

const cssHeight = computed(() =>
  typeof props.size === 'number' ? `${props.size}px` : props.size,
)

const isTextVariant = computed(() => props.variant === 'lockup' || props.variant === 'wordmark')

const grooveWidth = computed(() => {
  if (props.opticalSmall && numericSize.value <= 20) return 12
  if (props.opticalSmall && numericSize.value <= 28) return 9.6
  return 7.25
})

const accentFill = computed(() =>
  props.monochrome ? 'currentColor' : 'var(--ui-primary, #c2410c)',
)

const markTransform = computed(() =>
  props.variant === 'tile' ? 'translate(46.08 46.08) scale(0.82)' : undefined,
)
</script>

<template>
  <span
    class="inline-flex items-center shrink-0 select-none"
    :style="variant === 'lockup' ? { gap: `${Math.round(numericSize * 0.28)}px` } : undefined"
  >
    <svg
      v-if="variant !== 'wordmark'"
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 512 512"
      :style="{ height: cssHeight, width: cssHeight }"
      :role="!isTextVariant && label ? 'img' : undefined"
      :aria-label="!isTextVariant && label ? label : undefined"
      :aria-hidden="isTextVariant || !label ? 'true' : undefined"
      class="shrink-0 origin-center transition-transform duration-500 ease-out"
      :class="intro ? 'keo-intro-disc' : active ? 'motion-safe:animate-[spin_8s_linear_infinite]' : 'motion-safe:group-hover:rotate-[18deg]'"
    >
      <rect v-if="variant === 'tile'" width="512" height="512" rx="112" class="fill-[#12110f]" />
      <g :transform="markTransform">
        <g :fill="variant === 'mark' ? 'currentColor' : accentFill" fill-rule="evenodd">
          <path d="M391.00 368.53C392.04 364.13 395.18 355.00 395.11 350.99C395.06 348.33 393.54 346.12 393.07 343.57C392.97 343.06 393.10 342.53 393.00 342.03C403.66 340.96 413.18 340.91 423.17 336.22C469.59 314.45 472.85 254.83 464.89 210.82C463.41 202.62 461.58 194.49 459.26 186.49C456.38 176.55 452.75 166.87 448.40 157.49C438.10 135.32 424.24 114.89 407.05 97.47C351.40 41.05 267.37 19.60 191.68 43.91C166.23 52.09 142.54 65.29 121.79 82.10C102.64 97.62 86.34 116.90 73.61 137.96C63.81 154.18 56.69 171.96 51.57 190.16C22.89 291.95 77.04 400.43 173.79 441.56C206.17 455.33 242.42 461.26 277.45 457.07C288.59 455.75 299.55 453.39 310.33 450.34C316.10 448.71 321.72 446.52 327.46 444.90C327.06 449.96 326.31 455.16 324.91 460.06C308.53 467.11 289.78 469.83 272.11 471.42C168.80 480.70 69.57 410.62 39.96 311.95C30.04 278.90 27.39 243.75 32.97 209.65C45.35 134.04 97.40 67.23 168.33 37.79C200.36 24.49 235.51 18.05 270.20 20.40C349.10 25.74 420.83 72.42 456.83 143.02C475.02 178.68 483.86 218.72 481.47 258.74C480.19 280.26 475.76 301.87 463.03 319.74C451.78 335.54 437.29 344.89 420.59 354.07C414.55 357.39 408.45 360.57 402.35 363.78C399.37 365.36 395.73 368.20 392.33 368.71C391.89 368.78 391.44 368.44 391.00 368.53Z" />
          <path d="M177.92 246.19A78.09 78.09 0 1 0 334.09 246.19A78.09 78.09 0 1 0 177.92 246.19ZM241.69 246.19A14.32 14.32 0 1 0 270.33 246.19A14.32 14.32 0 1 0 241.69 246.19Z" />
          <path d="M332.56 492.00C332.51 491.52 331.99 491.19 331.90 490.72C331.54 488.67 332.48 485.95 332.75 483.91C333.50 478.21 334.36 472.54 335.30 466.87C337.96 451.00 340.53 435.11 342.98 419.22C346.97 393.39 351.45 367.62 356.01 341.89C360.42 317.00 364.42 292.03 369.27 267.22C370.97 258.56 372.44 249.54 376.64 241.67C384.27 227.35 401.14 218.05 417.11 223.72C442.04 232.58 442.41 267.02 428.83 285.60C424.04 292.15 416.71 297.72 408.74 299.66C405.77 300.38 402.31 300.76 399.46 299.34C398.33 298.78 397.78 297.92 396.81 297.25C395.86 294.23 396.13 291.80 398.04 289.24C398.81 288.89 399.42 288.25 400.23 287.92C403.78 286.48 407.29 286.54 410.80 284.46C419.21 279.49 423.11 269.85 424.14 260.52C424.81 254.37 424.33 247.49 420.66 242.28C413.72 232.44 400.79 233.44 393.11 241.77C386.93 248.47 385.21 257.68 383.57 266.31C381.48 277.33 379.29 288.29 377.64 299.39C376.63 306.18 375.43 313.08 376.34 319.96C377.25 326.82 379.88 333.28 382.39 339.67C383.60 342.76 385.37 346.09 385.71 349.43C386.16 353.83 384.16 358.67 383.05 362.88C380.71 371.77 378.49 380.68 376.26 389.60C372.41 404.92 368.78 420.29 364.97 435.62C362.78 444.45 360.98 453.70 357.60 462.16C352.64 474.60 343.79 484.83 332.56 492.00ZM361.40 361.51A6.58 6.58 0 1 0 374.56 361.51A6.58 6.58 0 1 0 361.40 361.51Z" />
          <path d="M252.40 435.90C252.47 435.38 252.28 434.85 252.34 434.32C252.74 430.79 254.69 426.98 256.24 423.84C259.80 416.64 264.34 409.79 270.44 404.47C278.49 397.45 288.84 392.28 297.93 386.66C312.81 377.45 327.53 367.72 342.87 359.33C342.87 359.87 343.17 360.38 343.19 360.91C343.33 364.03 341.40 371.90 340.76 375.37C340.14 378.77 339.59 382.17 338.99 385.57C338.60 387.79 338.50 390.22 337.89 392.39C337.73 392.93 337.37 393.40 337.23 393.95C330.81 397.74 323.96 400.82 317.25 404.08C310.27 407.47 303.33 410.95 296.41 414.46C286.68 419.42 276.96 424.42 267.11 429.14C264.00 430.63 260.88 432.10 257.81 433.67C256.58 434.30 255.30 435.25 254.00 435.68C253.49 435.85 252.90 435.72 252.40 435.90Z" />
        </g>
        <g
          fill="none"
          :stroke="variant === 'mark' ? 'currentColor' : accentFill"
          :stroke-width="grooveWidth"
          stroke-linecap="round"
        >
          <path pathLength="1" :class="intro ? 'keo-intro-groove' : undefined" d="M74.92 245.21A181.09 181.09 0 0 1 254.82 65.10" />
          <path pathLength="1" :class="intro ? 'keo-intro-groove' : undefined" d="M107.69 245.22A148.33 148.33 0 0 1 254.75 97.87" />
          <path pathLength="1" :class="intro ? 'keo-intro-groove' : undefined" d="M140.59 245.36A115.43 115.43 0 0 1 254.45 130.77" />
          <path pathLength="1" :class="intro ? 'keo-intro-groove' : undefined" d="M351.27 313.37A116.57 116.57 0 0 1 257.00 362.75" />
        </g>
      </g>
    </svg>
    <span
      v-if="isTextVariant"
      class="font-display font-bold tracking-[-0.03em] leading-none"
      :class="intro ? 'keo-intro-wordmark' : undefined"
      :style="{
        fontSize: `${Math.round(numericSize * 0.72)}px`,
      }"
    >
      {{ label || 'Kéo' }}
    </span>
  </span>
</template>
