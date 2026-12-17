# Final Dish Image Generation

## Objective

Generate an AI image for the final dish produced during the Cooking phase.

## Requirements

1. After DishGenerator generates the final dish, use its name, description, and selected ingredients to construct an image-generation prompt.
2. Call OpenAI Images API to generate one dish illustration.
3. Save the generated PNG under the frontend public assets directory.
4. Add `image_path` to the dish result.
5. Return `image_path` through the existing cooking/evaluation response flow.
6. Display the image prominently on the final dish result screen.

## Image Style

- Same dark fantasy alchemy kitchen art direction as ingredient illustrations.
- Square 1:1 composition.
- The completed dish is the main subject.
- Premium fantasy RPG food concept art.
- Detailed, appetizing, cinematic presentation.
- Purple magical ambience and warm amber lighting.

## Technical Requirements

- Reuse the existing OpenAI client and image-generation configuration where appropriate.
- Keep image generation separate from DishGenerator's text-generation responsibility.
- Introduce a dedicated DishImageGenerator service if appropriate.
- Do not regenerate the dish text just to generate its image.
- Store the image path with the dish result.
- Handle image-generation failures gracefully. The game must still finish and display its text result if image generation fails.
- Do not expose API keys to the frontend.
- Do not generate images during Draft or Exchange.

## UI

- Display the final dish image prominently above or beside its name.
- Show the dish description and evaluation score.
- Preserve the existing evaluation layout.
- Use a fallback placeholder if image generation fails.

## Verification

- Complete a full game and verify that the final dish image is generated.
- Verify the image corresponds to the actual dish description and ingredients.
- Verify evaluation still works if image generation fails.
- Verify the final image is accessible from the frontend.